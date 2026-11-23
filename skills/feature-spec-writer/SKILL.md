---
name: feature-spec-writer
description: >-
  Translate plain-English ideas into crisp, scoped engineering prompts and
  feature specs for AI coding agents. Use when a non-coder or solo builder
  wants to turn a rough feature request, UI tweak, or bug report into a
  structured prompt for T3 Code, Claude Code, or Codex without
  triggering agent scope creep.
---

# Feature Spec Writer

Transform rough, non-technical feature ideas into unambiguous, tightly scoped prompts that AI coding agents can execute cleanly in a single Pull Request.

## When to Use

- Turning a 1–2 sentence idea into an actionable prompt for a T3 Code thread.
- Breaking a large, vague goal (e.g., "add user billing") into small, atomic PR-sized tasks.
- Writing bug-fix prompts that prevent an agent from rewriting unrelated parts of the codebase.

## Workflow

1. **Clarify Ambiguities (Max 3 Questions)**: If the user's idea leaves critical behavior undefined (e.g., where a button goes, what happens on error, whether data persists to a database), ask at most 3 concrete, multiple-choice-style questions. If the request is already clear, skip straight to drafting.
2. **Enforce Atomic Scope**: If the requested feature touches more than one major subsystem (e.g., database schema + auth + new UI dashboard), split it into ordered, single-PR milestones (`PR 1`, `PR 2`, `PR 3`) so each diff stays small and reviewable.
3. **Draft the Agent Prompt**: Output a ready-to-paste prompt formatted with four clear blocks:
   - **Goal**: One sentence describing the exact user-facing outcome.
   - **Requirements & Acceptance Criteria**: Bullet list of verifiable behaviors ("When X happens, Y appears").
   - **Constraints & Do-Not-Touch Boundaries**: Explicit list of files, dependencies, and existing behaviors the agent must leave untouched.
   - **Execution Protocol**: Instruct the agent to (1) inspect relevant files and propose a brief plan first, (2) implement the changes, and (3) run the build/test check before concluding.

## Gotchas

- **Vague Verbs**: Replace words like "improve," "modernize," or "clean up" with observable UI or data behaviors so the agent cannot invent extra work.
- **One-Shot Mega-Prompts**: Never bundle unrelated UI redesigns with backend logic in one spec; keep each spec mapped to one atomic Pull Request.
- **Skipping the Plan Step**: Always include the instruction to propose a short plan before editing files so the user can catch misunderstandings before diffs are generated.
