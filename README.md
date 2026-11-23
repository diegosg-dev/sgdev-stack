<img src="assets/icon.svg" width="64" height="64" alt="">

# sgdev-stack

Personal repository for storing, organizing, and developing Agent Skills (`SKILL.md` packages) for T3 Code, Antigravity, Codex, and Claude Code.

## Included Skills

| Skill | Purpose |
| --- | --- |
| [`agents-md-architect`](skills/agents-md-architect/SKILL.md) | Generate and audit concise `AGENTS.md` / `CLAUDE.md` guardrail files for repositories. |
| [`council`](skills/council/SKILL.md) | Run a four-provider high-reasoning review/feedback council (`council`). |
| [`feature-spec-writer`](skills/feature-spec-writer/SKILL.md) | Turn rough ideas into scoped, single-PR engineering prompts for coding agents. |
| [`fix-devin-feedback`](skills/fix-devin-feedback/SKILL.md) | After a PR is opened or pushed, wait for the "Devin check" comment, fix every listed item plus unresolved Devin Review findings, push to the same branch, and repeat until it reports "Safe to merge". |
| [`glm-swarm`](skills/glm-swarm/SKILL.md) | Coordinate a parallel fleet of Mistral Vibe GLM-5.3 workers via `delegate_task`. |
| [`pr-writer`](skills/pr-writer/SKILL.md) | Write high-signal Pull Requests with subagent attribution and immediate Before & After comparisons for UI changes. |
| [`session-reflector`](skills/session-reflector/SKILL.md) | Distill completed sessions into reusable skill updates or new skills. |
| [`t3-code-git-workflow`](skills/t3-code-git-workflow/SKILL.md) | Practical Git, worktree, and GitHub PR workflow guide for solo builders in T3 Code. |

## Repository Structure

```text
sgdev-stack/
├── AGENTS.md                  # Guardrails & conventions for agents developing skills here
├── CLAUDE.md                  # Pointer to AGENTS.md for Claude Code
├── README.md
├── assets/                    # Repo icon and branding
├── scripts/
│   ├── validate-skills.ps1    # Validates SKILL.md frontmatter & naming conventions
│   └── sync-skills.ps1        # Syncs skills/ to local Antigravity, Codex & Devin directories
└── skills/
    └── <skill-name>/
        ├── SKILL.md           # Required skill definition (YAML frontmatter + instructions)
        ├── scripts/           # Optional helper scripts
        ├── references/        # Optional reference documentation
        └── examples/          # Optional templates or examples
```

## Developing & Validating Skills

1. Create a new folder `skills/<skill-name>/` in `kebab-case`.
2. Add `SKILL.md` with YAML frontmatter (`name` matching the folder name and a clear `description` with trigger phrases).
3. Validate all skills before committing:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/validate-skills.ps1
```

## Syncing Locally

Preview or sync skills to your local Antigravity, Codex, and Devin skill directories:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1
```
