# Subworker Brief Template

Skeleton for a single-worker `delegate_task` brief. Paste it into `task`,
fill in every section, and delete anything the worker cannot need. The brief
is the worker's entire context: `delegate_task` passes no parent history with
it. The worker reads the repo itself, so keep the brief to pointers and
decisions — never paste file contents into it.

---

**Title:** `<short-job-name>` (e.g., `impl-auth`, `research-rate-limits`)
**Role:** `implementation` | `research` | `review` | `design` | `test` | `general`

## 1. The job

- What done looks like, in a few sentences.

## 2. Owned scope

- Exact files, directories, modules, or questions this worker owns, as paths.

## 3. Context & contracts

- Only settled decisions, interfaces, types, schemas, or constraints the
  worker cannot infer from the repo. No pasted file contents.

## 4. Execution rules

- Do the work yourself; never spawn subagents.
- Read and obey repo rules (e.g., `AGENTS.md` at the repo root).
- Keep diffs focused on the owned scope.
- Worktree workers: commit cleanly on your worktree branch; never push unless
  explicitly requested.

## 5. Definition of done

- Build/lint/test commands to run, exactly as they should be invoked.
- Run them and include the verification output in your report.
- Final report with: `[done]` status, files changed, commit SHA (if
  worktree), verification output, and any blockers.
