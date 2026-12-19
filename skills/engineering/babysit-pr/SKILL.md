---
name: babysit-pr
description: >-
  Monitor a pull request through CI, Devin Review / "Devin check" verdicts,
  CodeRabbit advisory feedback, and review threads, fixing issues until ready
  to merge. Use when the user asks to monitor, watch, or babysit a PR, or to
  fix Devin feedback after opening or pushing a PR.
---

# Babysit PR

Monitor an open pull request end-to-end through CI checks, **Devin check** verdicts, inline review threads, and base-branch updates—fixing real issues along the way until the PR is ready for the user to merge.

## Waiting

Never write your own polling loop or `sleep` loop. Use one watcher per PR:

- **In T3 Code:** Handle current checks, comments, and Devin feedback first, ensure the PR is linked (`link_pull_request`), then call `watch_pull_request` and end your turn. Call `unwatch_pull_request` before handing off, blocking, or asking the user a question.
- **Outside T3 Code (Codex, Claude Code, Devin CLI, etc.):** Run the cross-platform watcher from this skill's directory:

```powershell
python scripts/pr-wait.py <pr> [--repo owner/name] [--until ready|green|any-change] [--no-devin] [--timeout 2700]
```

Exit codes: `0` = ready/green/merged, `1` = action needed (failed check, Devin `Needs changes`, unresolved threads, `BEHIND`/`DIRTY`, closed, or timed out), `2` = bad input or duplicate watcher.

- If a wake needs no action, end your turn silently (never spam "still waiting"). Outside T3 Code, mention once that you are waiting for checks / Devin's verdict.
- If watching fails on GitHub rate limits, check `gh api rate_limit --jq .resources.graphql` and fall back to REST endpoints (`gh api repos/<owner>/<repo>/pulls/<n>`, `.../commits/<sha>/check-runs`, `.../issues/<n>/comments`, `.../pulls/<n>/comments`) when GraphQL is low.

## Devin Review & "Devin check" Verdict (Gating)

When Devin is active on the repository:

- **The green `Devin Review` check only means the review finished—it is NOT a verdict.** Never report that a PR passed review because of that check alone.
- The actual gating verdict is the newest PR comment whose body contains the heading **Devin check** and whose timestamp is newer than the latest commit/push on the branch:
  - **Safe to merge** (with green required CI, zero unresolved threads, and an up-to-date base branch) → stop watching and report ready.
  - **Needs changes** → read every numbered item in the latest **Devin check** comment AND every unresolved inline Devin Review thread (`gh api repos/{owner}/{repo}/pulls/{number}/comments`).
- Fix every valid numbered item in order, starting with items marked as blocking merge. Frontend/UI files (`.tsx`, web/dashboard, scripts, etc.) count too—do not skip items because they live in another part of the codebase, and do not touch unrelated files.
- **Round cap (max 4 rounds):** If 4 fix-and-push rounds pass without reaching **Safe to merge** (or if the same items keep coming back), stop, unwatch, and tell the user which items keep recurring.
- On repositories without Devin Review, pass `--no-devin` (or `--until green`) so readiness gates on required CI checks, unresolved threads, and merge state instead.

## Reviews, CodeRabbit & CI

- Act only on checks and comments newer than the latest push, plus any still-unresolved review threads.
- Verify every bot finding against the actual code before changing anything, and separate real breaks from CI flakes.
- **CodeRabbit is advisory:** Fix real bugs it catches, but never wait for it or hold a merge on it.
- Dismiss false positives or low-value asks with a clear written reason and resolve the thread. When posting a GitHub comment on the user's behalf, prefix it with a short agent note:

```markdown
> [!NOTE]
> Agent responding on behalf of the PR author.
```

- **Verify before pushing:** Run the repository's own lint, typecheck, test, or build checks (check `AGENTS.md`, `package.json`, or CI workflows) and fix anything that fails. Commit with a message referencing the fixed items/findings and push to the **same branch** (never open a new PR, never push directly to `main`/`master`).
- **Keep the PR small:** Prove each fix, keep a permanent test only if it clears the repo's testing bar, and prefer deleting or narrowing code. If review fixes start growing the PR meaningfully, stop immediately, unwatch, and check with the user.

## Base Branch & Merge

- Run `git fetch` and check the base branch (`main` / `master`) before calling the PR ready or merging (`watch_pull_request` alerts on conflicts, not `BEHIND`). Rebase if `BEHIND`, `DIRTY`, or if new base commits touch this PR's files, then push with `--force-with-lease`.
- If another PR makes this one obsolete, unwatch, report it, and ask before closing unless closure was explicitly authorized.
- **Never merge unless explicitly requested.** Otherwise, unwatch and report in plain English:
  - Final status (including the **Devin check** verdict when applicable) and the PR link
  - One line per item fixed
  - Any item dismissed or not fixed, and why
