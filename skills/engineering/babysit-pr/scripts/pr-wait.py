#!/usr/bin/env python3
"""pr-wait.py: watch one GitHub pull request and print one line per real event.

  python scripts/pr-wait.py <pr> [--repo owner/name] [--until ready|green|any-change]
                                 [--interval 20] [--timeout 2700] [--no-devin]

<pr> is a PR number or PR URL. Without --repo, the repo comes from the URL or
from the current checkout. Stdout carries only events, one line each. Progress
and non-fatal errors go to stderr. Works on Windows, macOS, and Linux.

--until
  green       required checks passed on the current head (every non-bot CI check
              when the base branch requires none)
  ready       green, Devin check verdict is "Safe to merge" (unless --no-devin),
              no unresolved review threads, and branch is not BEHIND/DIRTY (default)
  any-change  stop after the first poll that prints an event

Exit codes
  0  the --until condition is met, or the PR merged
  1  action needed: a required check failed, Devin check says "Needs changes",
     branch conflicts with base, PR closed, `ready` blocked by unresolved
     threads or a BEHIND branch, timeout reached, or GitHub stayed unreachable
  2  bad arguments, unknown PR, or another pr-wait already watches this PR

Events
  - a required check failed (name and link)
  - all checks finished on the head (one summary line)
  - a new comment, review, thread, or thread reply from someone other than the
    PR author or the gh user
  - Devin Review check finished or a new "Devin check" verdict arrived on the
    current push (Safe to merge / Needs changes)
  - CodeRabbit finished on the head (advisory only; never waited on)
  - the base branch moved and the new commits touch files in this PR
  - merge state became BEHIND or DIRTY
  - the PR merged or closed

State lives in %LOCALAPPDATA%/pr-wait/ on Windows or ~/.local/state/pr-wait/ on
POSIX. A lock prevents duplicate watchers for the same PR. A state file lets a
restarted watcher report what arrived while no watcher ran.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any, NoReturn

if os.name == "nt":
    import msvcrt
else:
    import fcntl

GATING_BOTS = ("devin",)
ADVISORY_BOTS = ("coderabbit",)
# CI and deploy bots report through checks. Their PR comments are status reports.
STATUS_BOTS = ("github-actions", "vercel", "netlify", "railway", "cloudflare")
if os.name == "nt":
    STATE_DIR = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")) / "pr-wait"
else:
    STATE_DIR = Path.home() / ".local" / "state" / "pr-wait"

# A state file older than this describes an old session. Start a fresh baseline
# instead of replaying hours of comments as new events.
STALE_STATE_SECONDS = 6 * 3600
MAX_FAILED_POLLS = 10
TRANSIENT = re.compile(
    r"HTTP (5\d\d|429)|rate limit|timed? ?out|connection (reset|refused)|EOF|"
    r"temporar|could not resolve host|TLS handshake|Something went wrong",
    re.IGNORECASE,
)
FAILED = ("fail", "cancel")
# gh pr checks buckets, worst first. Duplicate names (push and pull_request runs
# of one job) collapse to the worst bucket.
RANK = {"fail": 4, "cancel": 3, "pending": 2, "pass": 1, "skipping": 0}
DEVIN_CHECK_HEADING = re.compile(r"(?:^|\n)\s*(?:#{1,6}\s*|\*{2})?devin\s+check(?:\*{2})?\b", re.IGNORECASE)
SAFE_TO_MERGE_RE = re.compile(r"\bsafe\s+to\s+merge\b", re.IGNORECASE)
NOT_SAFE_TO_MERGE_RE = re.compile(r"\bnot\s+safe\s+to\s+merge\b", re.IGNORECASE)
NEEDS_CHANGES_RE = re.compile(r"\bneeds\s+changes\b", re.IGNORECASE)

QUERY = """
query($owner: String!, $name: String!, $number: Int!) {
  viewer { login }
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      url state headRefOid baseRefName mergeStateStatus
      author { login }
      baseRef { target { oid } }
      commits(last: 1) {
        nodes { commit { oid committedDate pushedDate } }
      }
      comments(last: 100) {
        nodes { id url body createdAt updatedAt author { login __typename } }
      }
      reviews(last: 100) {
        nodes { id url state body createdAt commit { oid } author { login __typename } }
      }
      reviewThreads(last: 100) {
        nodes {
          isResolved path line
          comments(first: 100) {
            nodes { id url body createdAt author { login __typename } }
          }
        }
      }
    }
  }
}
"""

Json = dict[str, Any]


class GhError(Exception):
    def __init__(self, message: str, transient: bool) -> None:
        super().__init__(message)
        self.transient = transient


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def log(message: str) -> None:
    print(f"pr-wait: {message}", file=sys.stderr, flush=True)


def fail(message: str, code: int = 2) -> NoReturn:
    # Fatal messages go to stdout so a caller or monitor sees why it stopped.
    print(f"pr-wait: {message}", flush=True)
    sys.exit(code)


def gh(args: list[str], allow: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess[str]:
    """Run gh. Retries transient failures (HTTP 5xx or 429, network) with backoff."""
    delay = 2
    for attempt in range(5):
        proc = subprocess.run(
            ["gh", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        transient = proc.returncode != 0 and bool(TRANSIENT.search(proc.stderr))
        if not transient and proc.returncode in allow:
            return proc
        lines = proc.stderr.strip().splitlines()
        message = lines[-1] if lines else f"gh exited {proc.returncode}"
        if not transient or attempt == 4:
            raise GhError(message, transient)
        log(f"gh {' '.join(args[:2])}: {message}; retry in {delay}s")
        time.sleep(delay)
        delay *= 2
    raise AssertionError("unreachable")


def gh_lines(args: list[str]) -> list[str]:
    return [line for line in gh(args).stdout.splitlines() if line]


def parse_iso(ts: str | None) -> float:
    if not ts:
        return 0.0
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def bot_name(text: str | None) -> str | None:
    """Which review bot a login or check name belongs to, if any."""
    lowered = (text or "").lower()
    return next((bot for bot in GATING_BOTS + ADVISORY_BOTS if bot in lowered), None)


def who(node: Json) -> tuple[str, bool]:
    author = node.get("author") or {}
    return author.get("login") or "ghost", author.get("__typename") == "Bot"


def plain(body: str) -> str:
    body = re.sub(r"<!--.*?-->", " ", body or "", flags=re.DOTALL)
    return html.unescape(re.sub(r"<[^>]+>", " ", body))


def snippet(body: str, limit: int = 100) -> str:
    text = re.sub(r"\s+", " ", plain(body)).strip()
    return text if len(text) <= limit else text[: limit - 3] + "..."


def digest(body: str) -> str:
    return hashlib.sha1(re.sub(r"\s+", " ", plain(body)).encode()).hexdigest()[:12]


def is_devin_check_comment(body: str) -> bool:
    return bool(DEVIN_CHECK_HEADING.search(plain(body)))


def parse_devin_verdict(body: str) -> str | None:
    text = plain(body)
    if NEEDS_CHANGES_RE.search(text) or NOT_SAFE_TO_MERGE_RE.search(text):
        return "needs_changes"
    if SAFE_TO_MERGE_RE.search(text):
        return "safe_to_merge"
    return None


def latest_devin_check(comments: list[Json], head_ts: float, head_short: str) -> tuple[Json | None, str | None]:
    """Find the newest 'Devin check' comment for the current push.

    Matches comments created after the latest commit timestamp, or updated after
    it while referencing the current head SHA.
    """
    candidates: list[tuple[float, Json]] = []
    for comment in comments:
        body = comment.get("body") or ""
        if not is_devin_check_comment(body):
            continue
        created = parse_iso(comment.get("createdAt"))
        updated = parse_iso(comment.get("updatedAt"))
        if head_ts == 0.0 or created >= head_ts or (updated >= head_ts and head_short in body):
            candidates.append((max(created, updated), comment))
    if not candidates:
        return None, None
    candidates.sort(key=lambda item: item[0])
    newest = candidates[-1][1]
    return newest, parse_devin_verdict(newest.get("body") or "")


def parse_target(raw: str | None, repo: str | None) -> tuple[str, int]:
    if raw is None or not raw.strip():
        fail("missing PR number. Usage: python scripts/pr-wait.py <pr> [--repo owner/name]")
    url = re.fullmatch(r"https?://github\.com/([^/\s]+/[^/\s]+)/pull/(\d+)(?:[/?#]\S*)?", raw.strip())
    number = re.fullmatch(r"#?(\d+)", raw.strip())
    if url:
        repo = repo or url.group(1)
        pr = int(url.group(2))
    elif number:
        pr = int(number.group(1))
    else:
        fail(f"'{raw}' is not a PR number or PR URL")
    if pr <= 0:
        fail(f"'{raw}' is not a valid PR number")
    if not repo:
        try:
            repo = gh(["repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"]).stdout.strip()
        except GhError as error:
            fail(f"no --repo given and the current directory has no GitHub repo ({error})")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        fail(f"'{repo}' is not owner/name")
    try:
        gh(["pr", "view", str(pr), "-R", repo, "--json", "number"])
    except GhError as error:
        if not error.transient:
            fail(f"cannot read {repo}#{pr}: {error}")
    return repo, pr


def lock(repo: str, pr: int) -> Any:
    """Hold a per-PR lock for the life of the process (Windows + POSIX)."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    lock_path = STATE_DIR / f"{repo.replace('/', '__')}__{pr}.lock"
    pid_path = STATE_DIR / f"{repo.replace('/', '__')}__{pr}.pid"

    if os.name == "nt":
        handle = open(lock_path, "a+b")
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            handle.close()
            try:
                pid = pid_path.read_text(encoding="utf-8").strip() or "unknown"
            except OSError:
                pid = "unknown"
            fail(
                f"pid {pid} already watches {repo}#{pr}, so this watcher exits to avoid "
                f"duplicate events. If no events reach you from it, stop pid {pid} and start again."
            )
        try:
            pid_path.write_text(str(os.getpid()), encoding="utf-8")
        except OSError:
            pass
        return handle

    handle = open(lock_path, "a+", encoding="utf-8")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        handle.seek(0)
        pid = handle.read().strip() or "unknown"
        fail(
            f"pid {pid} already watches {repo}#{pr}, so this watcher exits to avoid "
            f"duplicate events. If no events reach you from it, run `kill {pid}` and start again."
        )
    handle.seek(0)
    handle.truncate()
    handle.write(str(os.getpid()))
    handle.flush()
    return handle


def required_checks(repo: str, base: str) -> set[str]:
    """Required check names for the base branch, from rulesets and classic branch protection."""
    sources = (
        (
            f"repos/{repo}/rules/branches/{base}",
            '.[] | select(.type == "required_status_checks") | .parameters.required_status_checks[].context',
        ),
        (f"repos/{repo}/branches/{base}/protection/required_status_checks", ".contexts[]?, .checks[]?.context"),
    )
    names: set[str] = set()
    for path, jq in sources:
        try:
            names.update(gh_lines(["api", path, "--jq", jq]))
        except GhError as error:
            if "HTTP 404" not in str(error):
                log(f"could not read required checks from {path}: {error}")
    return names


class Watcher:
    def __init__(
        self,
        repo: str,
        pr: int,
        until: str,
        interval: int,
        require_devin: bool,
        timeout: int,
    ) -> None:
        self.repo = repo
        self.pr = pr
        self.until = until
        self.interval = interval
        self.require_devin = require_devin
        self.timeout = timeout
        self.started_at = time.monotonic()
        self.owner, self.name = repo.split("/")
        self.path = STATE_DIR / f"{repo.replace('/', '__')}__{pr}.json"
        state = self.load()
        self.baseline = state is None
        self.state: Json = state or {"reported": [], "summaries": {}, "base_oid": None, "merge_state": None}
        self.reported: set[str] = set(self.state["reported"])
        self.printed: set[str] = set()
        self.events = 0
        self.required: set[str] | None = None
        self.prev_snapshot: list[tuple[str, str]] | None = None
        self.pr_files: dict[str, set[str]] = {}

    def load(self) -> Json | None:
        try:
            if time.time() - self.path.stat().st_mtime > STALE_STATE_SECONDS:
                return None
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def save(self) -> None:
        self.state["reported"] = sorted(self.reported)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state), encoding="utf-8")
        tmp.replace(self.path)

    def say(self, line: str) -> None:
        if line not in self.printed:
            self.printed.add(line)
            print(f"#{self.pr} {line}", flush=True)

    def emit(self, key: str, line: str) -> None:
        """Print an event once per PR, across restarts."""
        if key in self.reported:
            return
        self.reported.add(key)
        if not self.baseline:
            self.events += 1
            self.say(line)

    def finish(self, code: int, lines: Sequence[str] = ()) -> NoReturn:
        for line in lines:
            self.say(line)
        self.save()
        sys.exit(code)

    def fetch_pr(self) -> Json:
        proc = gh([
            "api", "graphql", "-f", f"query={QUERY}",
            "-f", f"owner={self.owner}", "-f", f"name={self.name}", "-F", f"number={self.pr}",
        ])
        data = json.loads(proc.stdout)["data"]
        pr = data["repository"]["pullRequest"]
        pr["viewer"] = data["viewer"]["login"]
        return pr

    def fetch_checks(self) -> dict[str, Json]:
        # gh pr checks exits 8 while checks are pending and 1 when one failed.
        proc = gh(
            ["pr", "checks", str(self.pr), "-R", self.repo, "--json", "name,bucket,link,description"],
            allow=(0, 1, 8),
        )
        if not proc.stdout.strip():
            if "no checks reported" in proc.stderr.lower():
                return {}
            raise GhError(proc.stderr.strip() or f"gh pr checks exited {proc.returncode}", False)
        checks: dict[str, Json] = {}
        for row in json.loads(proc.stdout):
            current = checks.get(row["name"])
            if current is None or RANK.get(row["bucket"], 2) > RANK.get(current["bucket"], 2):
                checks[row["name"]] = row
        return checks

    def base_overlap(self, head: str, old: str, new: str) -> list[str]:
        """Files this PR touches that the new base commits also touch."""
        try:
            if head not in self.pr_files:
                self.pr_files[head] = set(gh_lines(["pr", "diff", str(self.pr), "-R", self.repo, "--name-only"]))
            moved = gh_lines(["api", f"repos/{self.repo}/compare/{old}...{new}", "--jq", ".files[].filename"])
        except GhError as error:
            log(f"could not compare base commits: {error}")
            return []
        return sorted(self.pr_files[head].intersection(moved))

    def behind(self, base: str, base_oid: str | None, head: str) -> str:
        """How far the head is behind its base, for the green and ready lines."""
        if not base_oid:
            return ""
        try:
            count = gh(["api", f"repos/{self.repo}/compare/{base_oid}...{head}", "--jq", ".behind_by"]).stdout.strip()
        except GhError:
            return ""
        return f"; {count} commit{'' if count == '1' else 's'} behind {base}"

    def poll(self) -> None:
        pr = self.fetch_pr()
        if pr["state"] == "MERGED":
            self.finish(0, [f"merged: {pr['url']}"])
        if pr["state"] == "CLOSED":
            self.finish(1, [f"closed without merging: {pr['url']}"])

        base = pr["baseRefName"]
        if self.required is None:
            self.required = required_checks(self.repo, base)
            gate = ", ".join(sorted(self.required)) or "none set, so every non-bot CI check gates"
            devin_mode = "Devin check required" if self.require_devin else "Devin check skipped (--no-devin)"
            log(f"watching {self.repo}#{self.pr} until {self.until}; required checks: {gate}; {devin_mode}")

        checks = self.fetch_checks()
        head = pr["headRefOid"]
        short = head[:7]
        commit_nodes = (pr.get("commits") or {}).get("nodes") or []
        last_commit = (commit_nodes[-1].get("commit") if commit_nodes else {}) or {}
        head_ts = max(
            parse_iso(last_commit.get("committedDate")),
            parse_iso(last_commit.get("pushedDate")),
        )
        mine = {who(pr)[0], pr["viewer"]}
        comments = pr["comments"]["nodes"]
        reviews = pr["reviews"]["nodes"]
        threads = pr["reviewThreads"]["nodes"]
        self.events = 0

        # Required checks. With no required checks configured, every non-bot CI check gates.
        gate = self.required or {name for name in checks if not bot_name(name)}
        label = "required check" if self.required else "check"

        def bucket(name: str) -> str:
            return checks[name]["bucket"] if name in checks else "pending"

        fail_lines: list[str] = []
        for name in sorted(gate):
            if bucket(name) in FAILED:
                link = checks[name]["link"]
                fail_lines.append(f"{label} failed: {name} {link}")
                self.emit(f"fail:{head}:{name}:{link}", fail_lines[-1])

        watched = {name: c for name, c in checks.items() if bot_name(name) not in ADVISORY_BOTS}
        gate_done = (not gate and not self.required) or (bool(gate) and all(bucket(n) != "pending" for n in gate))
        all_done = gate_done and all(c["bucket"] != "pending" for c in watched.values())
        snapshot = sorted((name, c["bucket"]) for name, c in watched.items())
        stable = snapshot == self.prev_snapshot
        self.prev_snapshot = snapshot
        green = gate_done and stable and not fail_lines

        # People and non-status bots talking.
        devin_comment, devin_verdict = latest_devin_check(comments, head_ts, short)
        devin_comment_id = devin_comment["id"] if devin_comment else None

        for comment in comments:
            if comment["id"] == devin_comment_id or is_devin_check_comment(comment.get("body") or ""):
                continue
            login, is_bot = who(comment)
            if login in mine or bot_name(login) or (is_bot and any(b in login.lower() for b in STATUS_BOTS)):
                continue
            self.emit(f"c:{comment['id']}", f"comment from {login}: {snippet(comment['body'])} {comment['url']}")

        for review in reviews:
            login, is_bot = who(review)
            if login in mine or is_bot:
                continue
            if review["state"] in ("APPROVED", "CHANGES_REQUESTED") or review["body"].strip():
                state = review["state"].lower().replace("_", " ")
                self.emit(f"c:{review['id']}", f"review from {login} ({state}): {snippet(review['body'])} {review['url']}")

        unresolved: list[str] = []
        for thread in threads:
            nodes = thread["comments"]["nodes"]
            if not thread["isResolved"] and nodes:
                unresolved.append(nodes[0]["url"])
            where = f"{thread['path']}:{thread['line']}" if thread["line"] else thread["path"]
            for index, comment in enumerate(nodes):
                login, _ = who(comment)
                if login in mine:
                    continue
                kind = "new thread" if index == 0 else "thread reply"
                self.emit(f"c:{comment['id']}", f"{kind} from {login} on {where}: {snippet(comment['body'])} {comment['url']}")

        # Devin Review check (informational) + "Devin check" verdict comment (gating).
        bot_status: dict[str, str] = {}
        devin_checks = {name: c for name, c in checks.items() if bot_name(name) == "devin"}
        if devin_checks:
            devin_check_done = all(c["bucket"] != "pending" for c in devin_checks.values())
            if devin_check_done:
                self.emit(
                    f"devin-check-run:{head}",
                    f"Devin Review check finished on {short} (not a verdict; waiting for 'Devin check' comment)",
                )
        if devin_comment is not None:
            verdict_digest = digest(devin_comment["body"])
            verdict_label = (
                "Safe to merge"
                if devin_verdict == "safe_to_merge"
                else "Needs changes"
                if devin_verdict == "needs_changes"
                else snippet(devin_comment["body"], 80)
            )
            bot_status["devin"] = f"Devin check: {verdict_label}"
            self.emit(
                f"devin-verdict:{head}:{devin_comment['id']}:{verdict_digest}",
                f"Devin check on {short}: {verdict_label} {devin_comment['url']}",
            )
        elif self.require_devin:
            if devin_checks:
                done = all(c["bucket"] != "pending" for c in devin_checks.values())
                bot_status["devin"] = "Devin Review finished, awaiting Devin check comment" if done else "Devin Review pending"
            else:
                bot_status["devin"] = "awaiting Devin check comment"

        # CodeRabbit (advisory only — reported, never waited on).
        cr_checks = {name: c for name, c in checks.items() if bot_name(name) == "coderabbit"}
        cr_summaries = [c for c in comments if bot_name(who(c)[0]) == "coderabbit"]
        cr_reviews = [r for r in reviews if bot_name(who(r)[0]) == "coderabbit"]
        if cr_checks or cr_summaries or cr_reviews:
            if cr_checks:
                cr_done = all(c["bucket"] != "pending" for c in cr_checks.values())
                desc = next(iter(cr_checks.values()))
                bot_status["coderabbit"] = f"coderabbit {desc['description'] or desc['bucket']} (advisory)"
            else:
                cr_on_head = any((r.get("commit") or {}).get("oid") == head for r in cr_reviews)
                cr_done = cr_on_head or any(short in s["body"] for s in cr_summaries)
                bot_status["coderabbit"] = f"coderabbit {'done' if cr_done else 'pending'} (advisory)"
            if cr_done:
                self.emit(f"bot:coderabbit:{head}", f"coderabbit finished on {short} (advisory, not waited on)")

        # Base branch and merge state.
        base_oid = ((pr.get("baseRef") or {}).get("target") or {}).get("oid")
        old_base = self.state["base_oid"]
        if base_oid and old_base and base_oid != old_base and not self.baseline:
            touched = self.base_overlap(head, old_base, base_oid)
            if touched:
                more = f" and {len(touched) - 5} more" if len(touched) > 5 else ""
                self.emit(
                    f"base:{base_oid}",
                    f"{base} moved to {base_oid[:7]} and touches files in this PR: {', '.join(touched[:5])}{more}",
                )
        if base_oid:
            self.state["base_oid"] = base_oid

        merge_state = pr["mergeStateStatus"]
        dirty_line = f"merge state is DIRTY: the branch conflicts with {base}, rebase it"
        behind_line = f"merge state is BEHIND: update the branch from {base} before merging"
        if merge_state != "UNKNOWN":
            if merge_state in ("BEHIND", "DIRTY") and self.state["merge_state"] != merge_state:
                line = dirty_line if merge_state == "DIRTY" else behind_line
                self.emit(f"merge:{merge_state}:{head}:{base_oid}", line)
            self.state["merge_state"] = merge_state

        # One summary line per head once all checks finish.
        counts: dict[str, int] = {}
        for c in watched.values():
            counts[c["bucket"]] = counts.get(c["bucket"], 0) + 1
        failed_names = sorted(name for name, c in watched.items() if c["bucket"] in FAILED)
        parts = [
            ", ".join(f"{n} {b}" for b, n in sorted(counts.items()))
            + (f" ({', '.join(failed_names)})" if failed_names else ""),
            f"required {sum(bucket(n) in ('pass', 'skipping') for n in self.required)}/{len(self.required)} green"
            if self.required
            else "",
            ", ".join(bot_status[b] for b in ("devin", "coderabbit") if b in bot_status),
            f"{len(unresolved)} unresolved threads",
            f"merge state {merge_state}",
        ]
        summary = "; ".join(p for p in parts if p)
        checks_key = f"checks:{head}"

        # Decide whether to stop.
        if self.until != "any-change":
            if merge_state == "DIRTY":
                self.finish(1, [dirty_line])
            if fail_lines:
                self.finish(1, fail_lines)
            if self.until == "ready" and self.require_devin and devin_verdict == "needs_changes" and devin_comment is not None:
                self.finish(1, [f"Devin check says Needs changes on {short}: {devin_comment['url']}"])
            if green and self.until == "green":
                self.reported.add(checks_key)
                self.finish(0, [f"green on {short}: {summary}{self.behind(base, base_oid, head)}"])
            devin_ok = (not self.require_devin) or (devin_verdict == "safe_to_merge")
            if green and devin_ok:
                if unresolved:
                    self.finish(1, [f"blocked by {len(unresolved)} unresolved threads on {short}: {' '.join(unresolved)}"])
                if merge_state == "BEHIND":
                    self.finish(1, [behind_line])
                self.reported.add(checks_key)
                self.finish(0, [f"ready on {short}: {summary}{self.behind(base, base_oid, head)}"])

        if all_done and (stable or self.baseline):
            self.emit(checks_key, f"checks finished on {short}: {summary}")
        if self.until == "any-change" and self.events:
            self.finish(0)

    def run(self) -> NoReturn:
        failures = 0
        while True:
            if self.timeout > 0 and (time.monotonic() - self.started_at) >= self.timeout:
                self.finish(1, [f"timed out after {self.timeout}s waiting for {self.until}"])
            try:
                self.poll()
                failures = 0
            except GhError as error:
                if not error.transient:
                    self.finish(1, [f"pr-wait stopped: {error}"])
                failures += 1
                log(f"poll failed ({failures}/{MAX_FAILED_POLLS}): {error}")
                if failures >= MAX_FAILED_POLLS:
                    self.finish(1, [f"pr-wait stopped: GitHub unreachable for {failures} polls: {error}"])
            else:
                self.save()
                if self.baseline:
                    log(f"baseline recorded for {self.repo}#{self.pr}; reporting only new events")
                self.baseline = False
            time.sleep(self.interval)


def main() -> None:
    configure_stdio()
    parser = argparse.ArgumentParser(
        prog="pr-wait.py",
        description="Watch a GitHub PR and print one line per real event.",
    )
    parser.add_argument("pr", nargs="?", help="PR number or URL")
    parser.add_argument("--repo", help="owner/name (default: from the URL or the current checkout)")
    parser.add_argument("--until", choices=("green", "ready", "any-change"), default="ready")
    parser.add_argument("--interval", type=int, default=20, help="seconds between polls (default 20, min 5)")
    parser.add_argument(
        "--timeout",
        type=int,
        default=2700,
        help="stop with exit 1 after this many seconds (default 2700 = 45m; 0 disables timeout)",
    )
    parser.add_argument(
        "--no-devin",
        action="store_true",
        help="do not wait for a 'Devin check' verdict comment when --until ready",
    )
    args = parser.parse_args()
    repo, pr = parse_target(args.pr, args.repo)
    _lock = lock(repo, pr)
    Watcher(
        repo=repo,
        pr=pr,
        until=args.until,
        interval=max(args.interval, 5),
        require_devin=not args.no_devin,
        timeout=max(args.timeout, 0),
    ).run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
