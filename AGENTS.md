# AGENTS.md

## Project Overview & Stack

`sgdev-stack` is a personal repository for storing, organizing, and developing Agent Skills (`SKILL.md` packages) compatible with T3 Code, Antigravity, Codex, and Claude Code. Skills are plain Markdown instructions with YAML frontmatter, optionally accompanied by helper scripts, examples, or reference docs, plus PowerShell automation in `scripts/`.

## Directory Map

- `skills/<stack>/<skill-name>/SKILL.md` — Individual skill definitions grouped by stack (`engineering` or `youtube`), one `kebab-case` folder per skill matching `name:` in frontmatter.
- `skills/<stack>/<skill-name>/scripts/` — Optional executable helpers for a skill.
- `skills/<stack>/<skill-name>/references/` — Optional deep-dive docs loaded on demand.
- `skills/<stack>/<skill-name>/examples/` — Optional reference templates or patterns.
- `scripts/` — Repository-level validation and local sync scripts (`validate-skills.ps1`, `sync-skills.ps1`, which flattens stacks when syncing).
- `assets/` — Repository branding assets (do not modify unless asked).

## Skill Authoring Rules

- Every skill must live at `skills/<stack>/<skill-name>/SKILL.md` (with `<stack>` in `engineering` or `youtube`) with valid YAML frontmatter containing `name` (exact match to `<skill-name>`, `kebab-case`, unique across stacks) and `description` (clear summary + trigger phrases/when to use).
- Keep `SKILL.md` concise and actionable; move lengthy reference material or templates into `references/` or `examples/`.
- Never hardcode machine-specific absolute paths (e.g., `C:\Users\...`), API keys, tokens, or raw session transcripts inside skills.

## Commands & Verification

Run the skill validator after adding or editing any skill before finishing a task:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/validate-skills.ps1
```

Optional dry-run of local skill sync:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1 -DryRun
```

## Strict Boundaries (Do Not Touch)

- Never commit or read `.env`, `.env.*`, credentials, tokens, or private keys.
- Never modify `assets/` or unrelated skills when working on a single skill.
- Never write directly to external user skill directories (`~/.codex/skills`, `~/.t3/...`) during normal edits unless the user explicitly asks to sync/install.

## Git & PR Hygiene

- Develop new skills or edits on a dedicated branch or T3 Code worktree rather than `master`/`main`.
- Keep diffs scoped to the requested skill(s) and explain why changes were made.
