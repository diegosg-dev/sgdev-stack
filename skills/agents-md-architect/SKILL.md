---
name: agents-md-architect
description: >-
  Generate and audit tailored AGENTS.md or CLAUDE.md guardrail files for
  software repositories. Use when the user starts a new project, forks a repo,
  wants to prevent AI coding agents from breaking folder structure, leaking
  .env secrets, skipping tests, or asks to write or improve project rules for
  T3 Code, Claude Code, or Codex.
---

# AGENTS.md Architect

Generate clean, high-leverage `AGENTS.md` (and `CLAUDE.md`) rule files that keep AI coding agents aligned with your repository architecture, safety boundaries, and verification standards.

## When to Use

- Setting up a newly created or forked repository before running AI coding agents in T3 Code.
- Fixing recurring agent mistakes such as scope creep, broken builds, or modified config files.
- Auditing an existing `AGENTS.md` or `CLAUDE.md` file to remove bloat and sharpen enforcement rules.

## Workflow

1. **Gather Minimal Context**: Identify the project's stack (e.g., Next.js, TypeScript, Python, R), package manager (`npm`, `pnpm`, `uv`), and key directories (`src/`, `app/`). If the user has not shared these, infer from any pasted `package.json`, `pyproject.toml`, or folder tree, or ask up to 3 quick questions.
2. **Structure the Guardrails**: Keep `AGENTS.md` concise (under 120 lines) so agents actually follow every rule instead of losing instructions in noise. Include these five sections:
   - **Project Overview & Stack**: One-paragraph summary of what the app does and its core technologies.
   - **Directory Map**: Where UI, backend/API, database schemas, and tests live so agents never dump files in the root folder.
   - **Commands & Verification**: Exact commands to run dev servers, linters, type checks, and tests (e.g., `npm run build`, `pytest`). Require agents to run verification before finishing a task.
   - **Strict Boundaries (Do Not Touch)**: Explicitly forbid modifying `.env`, lockfiles (unless requested), CI workflows, or unrelated features.
   - **Git & PR Hygiene**: Instruct agents to work on feature branches/worktrees, keep diffs minimal, and explain why changes were made.
3. **Deliver Copy-Paste Output**: Output the complete `AGENTS.md` inside a clean fenced code block so the user can save it directly to their repository root. If they also use Claude Code, note that `CLAUDE.md` can symlink or mirror `AGENTS.md`.

## Gotchas

- **Over-Stuffing Rules**: Do not paste 500 lines of generic style advice. Long rule files dilute attention and cause agents to ignore critical safety constraints.
- **Missing Verification Commands**: Always include a concrete build or test command; without one, agents assume their code compiles without checking.
- **Secret Exposure**: Explicitly list `.env`, `.env.local`, and credential files under forbidden targets so agents never read or commit secrets.
