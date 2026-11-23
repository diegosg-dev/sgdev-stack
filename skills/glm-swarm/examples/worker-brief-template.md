# Worker Brief Template

Skeleton for a `delegate_task` worker brief. Paste it into `task`, fill in
every section, and delete anything the worker cannot need. The brief is the
worker's entire context: `delegate_task` passes no parent history with it.

---

**Title:** `<short-job-name>` (e.g., `auth-api`, `ui-settings`, `verifier-auth`)
**Role:** `implementation` | `research` | `review` | `design` | `test` | `general`

## 1. Owned scope

- Exact files, directories, modules, or questions this worker exclusively owns.

## 2. Boundaries

- Files/areas owned by other workers or otherwise out of scope.
- Repo rules that apply (e.g., read and obey `AGENTS.md` at the repo root).

## 3. Context & contracts

- Interfaces, types, schemas, and settled decisions from earlier waves that
  the worker cannot easily infer.

## 4. Execution rules

- Do the work yourself; never spawn subagents.
- Keep diffs focused on the owned scope.
- Worktree authors: commit cleanly on your worktree branch; never push unless
  explicitly requested.

## 5. Definition of done

- Build/lint/test commands to run, exactly as they should be invoked.
- Final report with: `[done]` status, files changed, branch/commit SHA (if
  worktree), verification output, and any blockers.
