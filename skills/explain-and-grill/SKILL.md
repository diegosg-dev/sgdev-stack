---
name: explain-and-grill
description: Explain a built feature tailored to the user's engineering level, run an interactive back-and-forth walkthrough to stress-test assumptions and trade-offs, and update GLOSSARY.md or docs/adr/ as decisions crystallize. Use after a feature or PR is built when the user wants to understand what was built, challenge decisions, or do a post-build "grill with docs".
---

# Explain and Grill

Walk the user through a feature that was just built, calibrated to their engineering background, then run an interactive back-and-forth to verify assumptions, surface trade-offs, and capture lasting docs (`GLOSSARY.md` and `docs/adr/`) as you go.

## 1. Ground yourself in what was built

Before explaining anything, inspect the actual changes:
- Check `git status`, `git diff` (or the branch diff against base), and the key files touched.
- Check if `GLOSSARY.md` or `docs/adr/` already exist so you use the project's canonical terms and respect prior decisions.
- Never guess file paths, symbols, or behavior you haven't read.

## 2. Explain the feature (calibrated, high-signal)

Present a clear, structured walkthrough without patronizing basics or line-by-line noise:
- **What changed & why:** The problem solved and the shape of the solution in 2–4 sentences.
- **Architecture & data flow:** How the pieces fit together (entry points, state/data flow, boundaries, external calls).
- **Key files:** Bullet list of the main files/symbols and each one's responsibility.
- **Trade-offs & assumptions:** What was chosen over alternatives, any shortcuts or constraints, and what could break or surprise someone later.

Keep it concise enough to read in one pass, then invite the user's questions or reactions.

## 3. Interactive back-and-forth (post-build grill)

Treat the conversation as a two-way design & code review:
- Answer the user's questions directly against the actual code.
- If the user's mental model or terminology conflicts with the code or `GLOSSARY.md`, call it out clearly and resolve which one is right.
- Ask focused follow-up questions in rounds (numbered, with your recommended answer) when an edge case, assumption, or trade-off in the built feature needs the user's call—especially around failure modes, boundaries, or reversibility.
- If the discussion reveals a bug or something the user wants changed, note it clearly and confirm before editing.

## 4. Update docs inline (lazily)

Follow the same discipline as `domain-modeling`:
- **GLOSSARY.md:** When a domain term is clarified or disambiguated during the walkthrough, update `GLOSSARY.md` (or create it if needed) right away. Keep it strictly about domain concepts—no implementation details.
- **ADRs (`docs/adr/NNNN-slug.md`):** Only offer or write an ADR when a decision in the built feature is all three:
  1. **Hard to reverse**
  2. **Surprising without context**
  3. **The result of a real trade-off**
- If none of those apply, skip the ADR.

## Done when

The user understands how the feature works, any open questions or edge cases are settled (and queued/fixed if needed), and any lasting terminology or architectural decisions are recorded.
