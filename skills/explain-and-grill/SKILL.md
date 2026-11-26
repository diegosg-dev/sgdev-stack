---
name: explain-and-grill
description: Explain a built feature tailored to the user's engineering level, run an interactive back-and-forth walkthrough to stress-test assumptions and trade-offs, and update GLOSSARY.md or docs/adr/ as decisions crystallize. Use after a feature or PR is built when the user wants to understand what was built, challenge decisions, or do a post-build "grill with docs".
---

# Explain and Grill

Walk the user through a feature that was just built, calibrated to their background, then run an interactive back-and-forth to verify assumptions, build real engineering intuition, and capture lasting docs (`GLOSSARY.md` and `docs/adr/`) as you go.

## User Context (Calibrate Every Walkthrough Here)

- **Background:** Economics student with light R and basic coding/AI familiarity, **no formal software engineering background**.
- **Baseline:** Assume **zero** prior knowledge of software architecture, networking, APIs, databases, auth, Docker/VPS, production ops, or Git/PR internals. Explain technical terms in plain English the first time they matter for the feature.
- **Goal:** Moving beyond local "AI slop" to shipping real, production-grade PRs. Needs to understand *what is going on* well enough to steer the AI, maintain the product, and build good engineering habits over time.
- **Preference:** Prioritize **why** and **the whole picture** (how pieces connect and what purpose each serves) over line-by-line **what/how** trivia. Keep it accessible without being patronizing, and leave room to go deeper when the user asks.

## 1. Ground yourself in what was built

Before explaining anything, inspect the actual changes:
- Check `git status`, `git diff` (or the branch diff against base), and the key files touched.
- Check if `GLOSSARY.md` or `docs/adr/` already exist so you use the project's canonical terms and respect prior decisions.
- Never guess file paths, symbols, or behavior you haven't read.

## 2. Explain the feature (whole picture + why first)

Present a clear, structured walkthrough tailored to the user context above:
- **Why this exists & the whole picture:** What problem was solved and how the pieces connect end-to-end (e.g., user action → frontend → API → database/external service), using a simple diagram or numbered flow when helpful.
- **Key parts & their purpose:** Group by responsibility (not every single line). For each main file or component, explain *why* it exists and what role it plays in plain language.
- **Production & engineering habits check:** Briefly call out anything important for real-world reliability (e.g., error handling, validation, security/secrets, edge cases, or what could break in production) and *why* it was done that way.
- **Trade-offs & steering points:** Where a choice was made over an alternative, and what parts you'd touch if you want to change behavior in a future PR.

Keep it scannable in one pass, then invite the user to ask questions, challenge anything, or zoom in on any technical layer.

## 3. Interactive back-and-forth (post-build grill)

Treat the conversation as a two-way walkthrough:
- Answer questions directly against the actual code, translating concepts into plain mental models first and adding technical depth when the user asks for it.
- If the user's mental model or terminology conflicts with the code or `GLOSSARY.md`, call it out clearly and resolve which one is right.
- Ask focused follow-up questions in rounds (numbered, with your recommended answer) when an edge case, assumption, or trade-off in the built feature needs the user's product/engineering call.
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

The user understands why the feature is built the way it is, how the parts connect, and how to steer future PRs—with open questions settled and any lasting terminology or architectural decisions recorded.
