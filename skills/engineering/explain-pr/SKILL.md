---
name: explain-pr
description: >-
  Explain a Pull Request, branch diff, or completed feature in plain English
  with intuitive mental models, real risks, a 2-minute verification check, and
  one engineering concept learned. Use when the user asks to "explain this PR",
  "what did you build", "walk me through the changes", "explain this in plain
  English", or wants to understand code changes without reading raw code.
---

# Plain-English PR Explainer

Turn any Pull Request, branch diff, or set of code changes into a crisp, zero-jargon walkthrough that builds real engineering intuition without overwhelming the reader.

## Grounding Rules

1. **Read the real changes first.** Inspect the actual PR (`pull_request_read` with `diff`/`body` or `git diff <base>...HEAD` + `git log`). Never guess what changed from filenames or memory.
2. **Verify scope.** Compare what the code actually touched against what was requested so hidden or unrelated edits are called out honestly.
3. **No raw-code walls.** Do not paste large code blocks or list every modified file path. Translate mechanics into behavior, data flow, and system boundaries.
4. **Keep it scannable.** Use short bullets, bold takeaways, and plain language. Aim for one screen of reading first; offer deeper detail only if asked.

## Audience & Explanation Style

- Assume a smart non-coder who thinks in systems, incentives, and cause-and-effect (and has light data/scripting intuition), not syntax.
- Use simple everyday or systems analogies where they make the mechanism click in seconds (e.g., an API contract as an order form, a migration as reshaping spreadsheet columns safely, idempotency as "clicking pay twice won't charge twice"). Skip forced metaphors.
- Explain **why** each design choice was made and what problem or failure mode it avoids. Never talk down to the reader.

## Output Structure

Always present the explanation in these five sections:

### 1. TL;DR — What Changed for You
- 2 to 3 bullets describing what the software now does differently (new capability, bug fixed, or guardrail added).
- 1 quick scope note: confirm whether changes stayed strictly on-target or touched anything extra.

### 2. How It Works (The Mental Model)
- Trace the flow in 3 to 5 numbered steps: **Trigger/Input → Core Rule/Logic → Output/Saved State**.
- Name the moving parts in plain English (e.g., "the browser sends X to the server, which checks Y before saving to Z") without drowning in symbol names.

### 3. What Could Break & Trade-offs
- List 2 to 3 honest risks, assumptions, or shortcuts (e.g., new environment variables needed, edge cases not handled, what could fail in production, or what tests did *not* run).
- If everything is safe and low-risk, say specifically *why* (e.g., read-only change, behind a toggle, covered by real tests).

### 4. Your 2-Minute Check
- Give 2 to 4 concrete steps the user can click or run right now to see the change working themselves.
- Include what "working" looks like and what a failure would look like.

### 5. 1 Concept From This PR
- Pick **one** real engineering concept demonstrated in this PR (e.g., schema validation, webhook, race condition, reverse proxy, separation of concerns, smoke test).
- Explain in 2 to 3 sentences: **what it means**, **where this PR used it**, and **why engineers care about it**.

End with one short prompt: *"Want me to zoom into any part of this, or are you ready to merge/ship?"*
