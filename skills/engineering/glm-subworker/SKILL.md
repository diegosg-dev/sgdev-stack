---
name: glm-subworker
description: >-
  Hand a task to a single Mistral Vibe GLM-5.3 subworker via T3 Code
  delegate_task for token-efficient delegation. Use when the user says "glm
  subworker", "glm-sub", "glm sub", "use a GLM sub", or asks to hand a task
  to one GLM subagent instead of a swarm — built for token-limited
  orchestrating models. For parallel multi-worker fleets, load glm-swarm
  instead.
---

# GLM-5.3 Subworker (Mistral Vibe)

Act as a **lean supervisor**: dispatch ONE GLM-5.3 subworker, keep your own
token spend minimal, then review and integrate its result. You are the scarce
resource; the subworker is not. Your job is a crisp brief and a short review —
never inline implementation, never a fleet.

Token-efficiency rules throughout:

- The subworker does the heavy lifting: reading files, implementation,
  debugging, builds, tests, research. You dispatch, wait, review, integrate.
- Never pre-read the codebase to "prepare" the brief. Give the worker file
  paths, commands, and settled decisions — pointers, not pasted content.
- Never restate the worker's report back to the user. Summarize it in one or
  two sentences and cite its thread `link`.
- No verifiers, reviewers, or second opinions by default. One max-reasoning
  worker that proves its own work (builds and tests passing) is the whole
  design.

## 1. Target Model (Strict)

Before the first `delegate_task` in a thread, call `orchestrator_capabilities`
(use `search: "glm"` if needed) to confirm Mistral Vibe and `glm-5-3` are
enabled.

Pin the provider and model on the subworker unless the user explicitly
overrides it:

```json
{
  "providerInstanceId": "acpRegistry_mistral_vibe",
  "model": "glm-5-3",
  "options": {
    "thinking": "max"
  }
}
```

- **Default to `thinking: "max"`.** One worker carries the whole task; depth
  replaces the breadth a fleet would have provided. Downshift to `high` only
  when the user explicitly asks for speed.
- If Mistral Vibe or `glm-5-3` is unavailable, report that to the user and
  stop. Never silently substitute another model or provider, and never fall
  back to native subagents, workflows, or CLIs.
- Only add `mode` inside `options` (e.g., `"auto-approve"`) if the user asks
  for it and `orchestrator_capabilities` lists it.
- Run the delegation exclusively with `delegate_task` — never create threads
  (`t3_thread_launch`, `create_threads`) to carry the work.

## 2. One Subworker by Default

1. **Hand the whole task to one worker.** Implementation, research, review,
   debugging, or a build — a single `delegate_task` owns it end to end. Do
   not slice the task into parallel pieces.
2. **Stay at one unless the user says otherwise.** If the task is genuinely
   parallel, say so and suggest `glm-swarm` rather than silently fanning out.
   Dispatch a second subworker only when the user explicitly asks for one.
3. **Go inline only when it is cheaper than a dispatch.** A single-file
   lookup to answer the user's question beats a delegation; anything
   multi-file or multi-step goes to the subworker.
4. **Name the worker by job.** Give the `delegate_task` a short, job-based
   `title` (e.g., `impl-auth`, `research-rate-limits`, `fix-flaky-tests`),
   never generic `agent-1`, and set `role` accurately (`implementation`,
   `research`, `review`, `design`, `test`, `general`).

## 3. Choose Workspace Isolation

- **Worker edits or builds code:** set `isolation: "worktree"`.
  - Worktrees branch from the parent commit and **exclude uncommitted
    edits**. Commit prerequisite shared changes before dispatching.
  - Never create the child's worktree via shell commands or ask the worker
    to create one.
- **Read-only research, review, or analysis (or the task needs uncommitted
  local edits):** set `isolation: "shared"`. Do not edit files in the shared
  checkout while the worker is still running.

## 4. Write One Lean, Self-Contained Brief

`delegate_task` starts the worker fresh with only `task` (no parent history).
Never include secrets in `task`. Build the brief from
`examples/subworker-brief-template.md` and keep it lean — the worker reads
the repo itself:

1. **The job:** what done looks like, in a few sentences.
2. **Owned scope:** the exact files, directories, or questions the worker
   owns, as paths. Pointers, never pasted file contents.
3. **Context & contracts:** only settled decisions, interfaces, or
   constraints the worker cannot infer from the repo.
4. **Execution rules:** do the work itself (never spawn subagents), keep
   diffs focused, obey repo rules (e.g., `AGENTS.md`), and for worktree
   workers commit cleanly on the worktree branch without pushing unless
   explicitly requested.
5. **Definition of done:** exact build/lint/test commands to run and a
   concise final report containing `[done]` status, files changed, commit
   SHA (if worktree), verification output, and any blockers.

Dispatch shape (target pinned per section 1):

```json
{
  "task": "<self-contained brief (section 4)>",
  "title": "impl-auth",
  "role": "implementation",
  "isolation": "worktree",
  "mode": "async",
  "target": {
    "providerInstanceId": "acpRegistry_mistral_vibe",
    "model": "glm-5-3",
    "options": { "thinking": "max" }
  }
}
```

## 5. Dispatch, Wait, Review Cheaply

- Launch with `mode: "async"`, record the `taskId`, tell the user in one line
  what the subworker owns, and end your turn to wait.
- Follow the running delegate's `next` instruction. **Never poll**
  (`task_status`, `sleep`, watchers, or timers) before completion wakes you.
- **When the result arrives, review the report, not the whole diff.** Spot
  check the riskiest files only for high-stakes changes; otherwise trust the
  worker's verification output.
- **Handle rework with a fresh dispatch.** For substantive rework or a
  re-check, start a NEW `delegate_task` containing the brief, the findings,
  and the objections — never `t3_thread_send`.
- **Fix tiny nits yourself.** One-line review fixes are cheaper inline than a
  re-dispatch.
- **Recover failures.** If the worker fails, stalls, or waits on a question,
  inspect its result and child thread. Answer pending questions via
  `t3_pending_request` on its `childThreadId` (pending approvals are the
  user's to grant, never yours). For substantive failures, `task_cancel` the
  worker and re-dispatch a fresh `delegate_task` with a corrected brief.
- **Cancel cleanly.** Stop a looping, superseded, or unwanted worker with
  `task_cancel` (never `t3_thread_interrupt` on a `childThreadId`).

## 6. Integrate and Report

- **Worktree worker:** merge or cherry-pick its branch, add any missing glue
  yourself if trivial, and run final end-to-end verification only when the
  worker's own proof is insufficient. Push to a remote only if the user asks.
- **Final report, one short paragraph:** what the subworker did, the
  verification results from its report, and any open blockers. Cite its child
  thread by its verbatim `link`. Do not paste the worker's full report.
