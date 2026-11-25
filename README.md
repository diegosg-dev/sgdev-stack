<img src="assets/icon.svg" width="64" height="64" alt="">

# sgdev-stack

Personal repository for storing, organizing, and developing Agent Skills (`SKILL.md` packages) for T3 Code, Antigravity, Codex, and Claude Code.

## Included Skills

| Skill | Purpose |
| --- | --- |
| [`agents-md-architect`](skills/agents-md-architect/SKILL.md) | Generate and audit concise `AGENTS.md` / `CLAUDE.md` guardrail files for repositories. |
| [`anti-ui-slop`](skills/anti-ui-slop/SKILL.md) | Uizze's anti-slop gate: real-screen evidence, a design contract, and a hard finish gate. Use when designing, redesigning, or reviewing a web or iOS interface. |
| [`council`](skills/council/SKILL.md) | Run a four-provider high-reasoning review/feedback council (`council`). |
| [`design-taste-frontend`](skills/design-taste-frontend/SKILL.md) | TasteSkill: opinionated direction for company websites — real photographs, one section per screen, quiet micro-interactions, browser-checked finish gate. Use when a page looks generic or "AI-made". |
| [`emil-design-eng`](skills/emil-design-eng/SKILL.md) | Emil Kowalski's design-engineering philosophy for UI polish, component interactions, and animation decisions. Use when reviewing press/hover states, popovers, tooltips, or transitions. |
| [`feature-spec-writer`](skills/feature-spec-writer/SKILL.md) | Turn rough ideas into scoped, single-PR engineering prompts for coding agents. |
| [`gemini-frontend-design`](skills/gemini-frontend-design/SKILL.md) | Google Gemini's own frontend design skill: tailored visual direction, format-matched opening screens, art-directed imagery, calibrated motion, and a pre-delivery visual critique. Use when creating or redesigning web interfaces. |
| [`glm-swarm`](skills/glm-swarm/SKILL.md) | Coordinate a parallel fleet of Mistral Vibe GLM-5.3 workers via `delegate_task`. |
| [`session-reflector`](skills/session-reflector/SKILL.md) | Distill completed sessions into reusable skill updates or new skills. |
| [`t3-code-git-workflow`](skills/t3-code-git-workflow/SKILL.md) | Practical Git, worktree, and GitHub PR workflow guide for solo builders in T3 Code. |
| [`thinkui`](skills/thinkui/SKILL.md) | Evidence habit: query the ThinkUI MCP server for how real products solved a design decision instead of inventing. |
| [`thinkui-anti-slop`](skills/thinkui-anti-slop/SKILL.md) | Settle each design decision with real captured screens, then pass a finish gate before calling a UI done. Use when a screen looks generic or templated, or before claiming a UI task is complete. |
| [`web-design-guidelines`](skills/web-design-guidelines/SKILL.md) | Vercel's Web Interface Guidelines as an audit skill: 100+ accessibility, UX, and performance rules. Use when asked to "review my UI" or "check accessibility". |

## Repository Structure

```text
sgdev-stack/
├── AGENTS.md                  # Guardrails & conventions for agents developing skills here
├── CLAUDE.md                  # Pointer to AGENTS.md for Claude Code
├── README.md
├── assets/                    # Repo icon and branding
├── scripts/
│   ├── validate-skills.ps1    # Validates SKILL.md frontmatter & naming conventions
│   └── sync-skills.ps1        # Syncs skills/ to local Antigravity & Codex directories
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

Preview or sync skills to your local Antigravity and Codex skill directories:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File scripts/sync-skills.ps1
```
