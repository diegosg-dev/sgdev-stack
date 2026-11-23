# Pull Request Template Example

Adapt sections to match the repository's PR template if one exists. Omit optional sections (`## Before & After`, `## Subagents used`, `## Risks & rollout`) when they do not apply—do not leave empty placeholders.

```markdown
## Summary

<!-- 1–3 sentences: what changed, why it was needed, and linked issues. -->
Fix overlapping action buttons in the thread header on narrow viewports by moving secondary actions into an overflow menu.

Closes #412

## Before & After

<!-- Required whenever UI, styling, layout, copy, or visual states changed. Place immediately after Summary. -->
| Before (390px) | After (390px) |
| --- | --- |
| ![Before - mobile header](https://github.com/user-attachments/assets/before-example) | ![After - mobile header](https://github.com/user-attachments/assets/after-example) |

<details>
<summary>Visual & behavioral delta</summary>

| Aspect | Before | After |
| --- | --- | --- |
| Narrow header (`< 640px`) | 4 inline buttons wrap onto 2 lines and clip title | Primary CTA stays inline; secondary actions collapse into `...` menu |
| Keyboard & focus | Tab order skips hidden overflow items | Arrow-key navigation and `Escape` close supported via menu primitive |

</details>

## What changed

- **Header layout (`ThreadHeader.tsx`)**: Extracted secondary actions into `HeaderOverflowMenu` below the `sm` breakpoint while preserving inline buttons on desktop.
- **Responsive styling**: Replaced fixed `min-w-[420px]` container width with `min-w-0 flex-1` so the thread title truncates cleanly.

## Subagents used

<!-- Include ONLY when subagents, delegate_task, swarm workers, or reviewers were used. -->
| Agent / Model | Scope & Role | Outcome |
| --- | --- | --- |
| UI Auditor (`research`) | Checked all callers of `ThreadHeader` | Confirmed 2 pages affected; no prop changes needed |
| Reviewer (`Codex / gpt-6-luna`) | Pre-PR diff & accessibility review | Flagged missing `aria-label` on trigger -> fixed |

## Verification

- `pnpm test -- ThreadHeader` — passed (14/14 tests)
- `pnpm typecheck` — passed
- Browser preview verified at `1280x800` and `390x844` (light & dark mode)

## Risks & rollout

- Low risk; purely presentational change behind no feature flag. No database or API changes.
```
