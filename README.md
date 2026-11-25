<img src="assets/icon.svg" width="64" height="64" alt="">

# sgdev-stack

Personal repository for storing, organizing, and developing Agent Skills (`SKILL.md` packages) for T3 Code, Antigravity, Codex, and Claude Code.

## Included Skills

### Engineering Stack (`skills/engineering/`)

| Skill | Purpose |
| --- | --- |
| [`agents-md-architect`](skills/engineering/agents-md-architect/SKILL.md) | Generate and audit concise `AGENTS.md` / `CLAUDE.md` guardrail files for repositories. |
| [`explain-pr`](skills/engineering/explain-pr/SKILL.md) | Explain a PR, diff, or completed feature in plain English with mental models, risks, a 2-minute check, and one engineering concept learned. |
| [`feature-spec-writer`](skills/engineering/feature-spec-writer/SKILL.md) | Turn rough ideas into scoped, single-PR engineering prompts for coding agents. |
| [`fix-devin-feedback`](skills/engineering/fix-devin-feedback/SKILL.md) | After a PR is opened or pushed, wait for the "Devin check" comment, fix every listed item plus unresolved Devin Review findings, push to the same branch, and repeat until it reports "Safe to merge". |
| [`glm-swarm`](skills/engineering/glm-swarm/SKILL.md) | Coordinate a parallel fleet of Mistral Vibe GLM-5.3 workers via `delegate_task`. |
| [`session-reflector`](skills/engineering/session-reflector/SKILL.md) | Distill completed sessions into reusable skill updates or new skills. |

### YouTube Stack (`skills/youtube/`)

| Skill | Purpose |
| --- | --- |
| [`council`](skills/youtube/council/SKILL.md) | Run a four-provider high-reasoning review/feedback council (`council`). |
| [`reframe`](skills/youtube/reframe/SKILL.md) | Teach expert domain terms and cross-field analogies, then rewrite a problem description using them (`/reframe`). |
| [`sharpen`](skills/youtube/sharpen/SKILL.md) | Make a task deeper rather than bigger, then rewrite the prompt with expert rigor and external checks (`/sharpen`). |

## Repository Structure

```text
sgdev-stack/
├── AGENTS.md                  # Guardrails & conventions for agents developing skills here
├── CLAUDE.md                  # Pointer to AGENTS.md for Claude Code
├── README.md
├── assets/                    # Repo icon and branding
├── scripts/
│   ├── validate-skills.ps1    # Validates SKILL.md frontmatter & naming conventions across stacks
│   └── sync-skills.ps1        # Flattens and syncs skills/ to local Antigravity, Codex & Devin directories
└── skills/
    ├── engineering/
    │   └── <skill-name>/
    │       ├── SKILL.md       # Required skill definition (YAML frontmatter + instructions)
    │       ├── scripts/       # Optional helper scripts
    │       ├── references/    # Optional reference documentation
    │       └── examples/      # Optional templates or examples
    └── youtube/
        └── <skill-name>/
            └── SKILL.md
```

## Developing & Validating Skills

1. Create a new folder `skills/<stack>/<skill-name>/` (`engineering` or `youtube`) in `kebab-case`.
2. Add `SKILL.md` with YAML frontmatter (`name` matching the folder name and a clear `description` with trigger phrases).
3. Validate all skills before committing:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/validate-skills.ps1
```

## Syncing Locally

Preview or sync skills (all stacks or a single `-Stack`) to your local Antigravity, Codex, and Devin skill directories:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1 -Stack engineering -DryRun
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1
```
