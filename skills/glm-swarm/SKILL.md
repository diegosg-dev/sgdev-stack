---
name: glm-swarm
description: >-
  Run a swarm-style fleet of parallel Mistral Vibe GLM-5.3 subagents (high or
  max reasoning, chosen per worker) via T3 Code delegate_task. Use when the
  user says "glm swarm", "glm-swarm", "vibe swarm", or asks to spin up a
  swarm of Mistral Vibe GLM-5.3 workers to split, implement, research, or
  verify a task in parallel.
---

# GLM-5.3 Swarm (Mistral Vibe)

Act as the **swarm coordinator**: plan, decompose, dispatch parallel workers,
review results, and integrate. Delegate bulk implementation, research, builds,
tests, and verification to workers; keep only quick read-only lookups and tiny
review fixes inline.

## 1. Target Model (Strict)

Before the first `delegate_task` in a thread, call `orchestrator_capabilities`
(use `search: "glm"` if needed) to confirm Mistral Vibe and `glm-5-3` are
enabled.

Pin the provider and model on every worker unless the user explicitly
overrides it:

```json
{
  "providerInstanceId": "acpRegistry_mistral_vibe",
  "model": "glm-5-3",
  "options": {
    "thinking": "<high | max>"
  }
}
```

**Reasoning level is your call per worker** — GLM usage is not a constraint:

- `max` when the slice needs depth — complex or subtle implementation, tricky
  debugging, security or design review.
- `high` when speed matters more than depth — routine slices, quick checks.
- Never downshift to save tokens. Mixing levels across one fleet is fine;
  note each worker's level in the roster.

- If Mistral Vibe or `glm-5-3` is unavailable, report that to the user and stop.
  Never silently substitute another model or provider, and never fall back to
  Antigravity native `swarm`, `invoke_subagent`, workflows, or CLIs.
- Only add `mode` inside `options` (e.g., `"auto-approve"`) if the user asks
  for it and `orchestrator_capabilities` lists it.
- Run the swarm exclusively with `delegate_task` subagents — never create
  threads (`t3_thread_launch`, `create_threads`) to carry swarm work.

## 2. Size and Split the Swarm

1. **Decompose into non-colliding slices.** Assign one worker per independent
   module, file group, feature slice, or research question. Never assign two
   authors to edit the same file.
2. **Size the fleet to the task.** One worker per real parallelizable slice:
   a couple for small jobs, a bigger fleet for big ones, and no fixed
   ceiling — spawn more workers, and more waves, whenever the task needs
   them. If the task is simple enough to finish quickly inline, spawn no
   fleet at all. Use the exact count the user requests. Do not split tightly
   coupled edits behind one file or interface.
3. **Include independent verifiers.** For multi-worker code changes, plan at
   least one dedicated verifier (`role: "review"` or `"test"`) per 2-4 authors
   to inspect diffs, check cross-module integration, and run tests.
4. **Name workers by job.** Give each `delegate_task` a short, job-based
   `title` (e.g., `auth-api`, `ui-settings`, `verifier-auth`), never generic
   `agent-1`, and set `role` accurately (`implementation`, `research`,
   `review`, `design`, `test`, `general`).

## 3. Choose Workspace Isolation

- **Parallel authors editing or building code:** set `isolation: "worktree"`.
  - Worktrees branch from the parent commit and **exclude uncommitted edits**.
    Ensure prerequisite shared changes are committed first before fanning out.
  - Never create a child's worktree via shell commands or ask the worker to
    create one.
- **Read-only researchers, reviewers, and verifiers (or single-writer tasks
  needing uncommitted local edits):** set `isolation: "shared"`.
  - Never edit files in the shared checkout while a shared-checkout reviewer is
    still inspecting it.

## 4. Write Self-Contained Worker Briefs

`delegate_task` starts each worker fresh with only `task` (no parent history).
Never include secrets in `task`. Build each brief from
`examples/worker-brief-template.md`; every worker brief must specify:

1. **Owned scope:** exact files, directories, or questions the worker owns.
2. **Boundaries:** files/areas owned by other workers or out of scope, plus
   applicable repo rules (e.g., `AGENTS.md`).
3. **Context & contracts:** interfaces, types, schemas, or settled decisions
   from earlier waves that the worker cannot easily infer.
4. **Execution rules:** do the work itself (do not spawn subagents), keep diffs
   focused, and for worktree authors commit cleanly on its worktree branch
   without pushing unless explicitly requested.
5. **Definition of done:** exact build/lint/test commands to run and a concise
   final report containing `[done]` status, files changed, branch/commit SHA
   (if worktree), verification output, and any blockers.

## 5. Fan Out in Parallel and Wait Properly

- Launch all independent workers in the current wave in a **single turn** using
  `delegate_task` with `mode: "async"`.
- Record each returned `taskId`, briefly report the active roster to the user
  (worker title, role, isolation, owned scope), and end your turn to wait.
- Follow each running delegate's `next` instruction. **Never poll**
  (`task_status`, `sleep`, watchers, or timers) before completion wakes you.

Per-worker dispatch shape (target pinned in section 1):

```json
{
  "task": "<self-contained worker brief (section 4)>",
  "title": "auth-api",
  "role": "implementation",
  "isolation": "worktree",
  "mode": "async",
  "target": {
    "providerInstanceId": "acpRegistry_mistral_vibe",
    "model": "glm-5-3",
    "options": { "thinking": "<high | max>" }
  }
}
```

Use `"isolation": "shared"` for read-only researchers, reviewers, and
verifiers, per section 3.

## 6. Coordinate, Verify, and Land Work

Because delegated workers run hub-and-spoke rather than on a shared peer board,
you act as the hub:

1. **Review as results arrive.** Inspect each completed worker's output against
   its brief and other workers' contracts. Pass settled interfaces/findings
   into the briefs of dependent Stage 2 workers.
2. **Run independent verification.** Dispatch verifier delegate(s) on the same
   Mistral Vibe `glm-5-3` target (reasoning per section 1) once author slices
   land. Verifiers report findings; authors fix them (never let a verifier
   edit alongside an active author).
3. **Handle rework cleanly.** Fix tiny review nits yourself. For substantive
   rework or fresh re-checks, start a **new** `delegate_task` containing the
   brief, findings, and objections—never use `t3_thread_send` for a new review or
   re-check.
4. **Recover failed or blocked workers.** When a worker fails, stalls, or
   waits on a question, inspect its result and child thread. Answer pending
   questions via `t3_pending_request` on its `childThreadId` (pending approvals
   are the user's to grant, never yours). For substantive failures,
   `task_cancel` the worker and re-dispatch a fresh `delegate_task` with a
   corrected brief.
5. **Cancel cleanly.** Stop looping, superseded, or unwanted workers with
   `task_cancel` (never `t3_thread_interrupt` on a `childThreadId`).
6. **Integrate worktrees.** Merge or cherry-pick approved worktree branches in
   dependency order, add any cross-slice glue, and run final end-to-end
   verification. Push to a remote only if the user asks.

## 7. Final Report

Summarize for the user:
- Worker roster and outcomes (citing any referenced child thread by its
  verbatim `link`).
- Integration/merge status and final verification command results.
- Any open blockers or follow-ups.
