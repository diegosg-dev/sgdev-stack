---
name: pr-writer
description: >-
  Write, structure, and open or update high-signal GitHub Pull Requests from
  real git diffs and verification results. Automatically documents subagents
  and delegates if used, and captures and embeds immediate Before & After
  comparisons whenever UI or visual changes are present. Use when asked to
  create a PR, open a PR, write or polish a PR description, update a PR body,
  or add before/after screenshots to a pull request.
---

# Pull Request Writer

Produce crisp, honest, reviewer-friendly Pull Requests grounded strictly in the actual diff, verified checks, subagents used, and visual Before & After evidence for UI changes.

## Workflow

1. **Inspect reality first** — Never write from memory. Run:
   - `git status`
   - `git log --oneline <base>..HEAD`
   - `git diff --stat <base>...HEAD` and `git diff <base>...HEAD`
   Check for `.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/`, or PR rules in `AGENTS.md` and honor required repo sections alongside this skill's rules.
2. **Verify PR hygiene** — Confirm you are on a feature branch (not `main`/`master`), no secrets (`.env`, keys, tokens) or unintended debug edits are staged/committed, and relevant build/lint/test commands ran after the final edit.
3. **Handle UI changes immediately** — If the diff alters anything visual or user-facing, capture and attach Before & Afters right away (see **UI Changes: Before & Afters** below).
4. **Document subagents if used** — If any subagents, `delegate_task` workers, swarm agents, or council members contributed, include a `## Subagents used` section (see **Subagents & Delegates** below). Omit it if none were used.
5. **Create or update the PR** — Use `pull_request_create` / `pull_request_update` when available (or `gh pr create` / `gh pr edit` plus `link_pull_request` if working in T3 Code). Check `examples/pr-template.md` for the full body layout.

## Writing Quality Rules

- **Title**: Specific, concise (<= 72 chars), and matches repo conventions (e.g., Conventional Commits `feat(scope): ...` if the repo uses them). State the outcome, not "Update files".
- **Summary**: 1–3 sentences explaining the problem, the approach, and any linked issue (`Closes #123` / `Refs #123`).
- **Changes**: Group bullets logically by behavior or module, explaining *why* and key trade-offs rather than dumping every touched filename.
- **Verification**: List exact commands run after the final edit and their real results (pass/fail counts). Explicitly call out anything skipped, mocked, or not run.
- **Risks / Follow-ups**: Include only when relevant (DB migrations, new env vars, feature flags, breaking changes, or known follow-up items). Omit empty boilerplate sections.

## UI Changes: Before & Afters

Treat any change to UI components, templates, styles/CSS, design tokens, layouts, icons/SVGs, user-facing copy, or Storybook/visual states as a UI change.

1. **Place `## Before & After` immediately after `## Summary`** so reviewers see the visual delta right away.
2. **Capture real matching states**:
   - Capture the **After** state on the current branch first (using browser preview tools, Playwright, dev server, or simulator screenshot tools) across the affected viewports/themes/states (e.g., desktop + mobile, light + dark, error/empty states if changed).
   - If a **Before** capture does not already exist from earlier in the session, create a temporary detached worktree on `<base>` (`git worktree add --detach <temp-dir> <base>`), capture the exact same route/state/viewport, and remove the temporary worktree (`git worktree remove <temp-dir>`) afterward. Never discard uncommitted work or risk losing local changes.
3. **Embed cleanly for GitHub**:
   - Never commit temporary screenshots into the repository tree unless the repo explicitly tracks visual snapshots there.
   - Never put local filesystem paths inside a GitHub PR body—they render as broken images for reviewers.
   - Use a side-by-side Markdown table when hosted image URLs are available:

     ```markdown
     ## Before & After

     | Before | After |
     | --- | --- |
     | ![Before - desktop](https://github.com/user-attachments/assets/...) | ![After - desktop](https://github.com/user-attachments/assets/...) |
     ```

   - **If automated image upload to GitHub is unavailable** (e.g., CLI-only `gh` without an asset upload URL):
     1. Immediately include a structured **Visual / Behavioral Comparison** table in `## Before & After` (covering layout, styling, states, and copy changes) so the PR already has a concrete Before & After immediately on creation.
     2. Save paired `before-*.png` and `after-*.png` screenshots in a non-repo scratch/artifact location, show them to the user in your reply, and tell the user they can drag-and-drop them into the `## Before & After` table on GitHub.
   - **If live rendering is impossible** (e.g., missing backend/credentials or headless component with no preview harness): state clearly why screenshots could not be captured and provide the closest concrete visual comparison (snapshot diff, rendered DOM/copy diff, or layout diagram).

## Subagents & Delegates

If subagents, `delegate_task`, swarm workers, or review councils were used during the work:

- Add `## Subagents used` (omit this section completely when no subagents were used).
- Summarize each contributor in a compact table:

  ```markdown
  ## Subagents used

  | Agent / Model | Scope & Role | Outcome |
  | --- | --- | --- |
  | Researcher (`research`) | Mapped auth middleware call sites | Identified 3 token refresh paths |
  | Reviewer (`Codex / gpt-6-luna`) | Read-only diff review | Caught missing null check -> fixed |
  ```

- If the `council` skill was also used, keep its `## Council review` table verbatim (placed before any model/harness footer) and either list non-council subagents under `## Subagents used` or omit `## Subagents used` if only council ran.
