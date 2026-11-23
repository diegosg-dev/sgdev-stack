---
name: session-reflector
description: >-
  Analyze completed conversations or work sessions to extract reusable
  workflows, lessons learned, and edge cases, then create new skills or update
  existing skills when valuable patterns emerge. Use when the user says
  "reflect", "retrospective", "capture what we learned", "turn this session into
  skills", "review what we did and update skills", or wants to distill a
  conversation into reusable agent instructions.
---

# Session Reflector

Review a completed conversation or engineering session, distill repeatable workflows and hard-won lessons, and persist them by creating new skills or refining existing ones.

## When to Use

- At the end of a problem-solving, coding, research, or planning session to capture reusable workflows.
- When a recurring mistake or edge case was solved and should be added as a rule or gotcha to an existing skill.
- When the user asks to reflect on what was done, run a retrospective, or audit whether new skills should be created or updated.

## Workflow

1. **Audit the Session**: Scan the conversation to identify:
   - Multi-step workflows or frameworks that worked well.
   - Mistakes, dead ends, or gotchas that required correction.
   - Domain rules, preferences, or constraints established during the thread.
2. **Filter for Signal Over Noise**: Discard one-off facts, temporary debugging outputs, and session-specific filenames or variables. Keep only patterns that are:
   - **Repeatable**: Likely to recur across future sessions.
   - **Non-trivial**: Adds structure, checklists, or constraints the agent would otherwise miss.
   - **Generalizable**: Expressible as clean rules independent of a single task.
3. **Map Against Existing Skills**: Compare extracted insights against existing user skills:
   - Update an existing skill if the session uncovered a new edge case, better step ordering, or sharper trigger condition for a topic already covered.
   - Create a new skill if the session established a distinct, reusable workflow with no existing home.
   - Skip persistence if the session was purely a one-off lookup or routine execution with no new reusable insight, and explain why.
4. **Summarize and Persist**: Present a concise reflection table or bullet summary showing:
   - **What Happened**: Key outcomes and friction points from the session.
   - **Skill Actions**: Which existing skills to update (and what is changing) or which new skill to create.
   - Immediately save the new or updated skills unless the user asked for a dry-run review first.

## Gotchas

- **Over-Creating Skills**: Not every conversation deserves a new skill. Prefer updating an existing skill with a sharper gotcha over spawning fragmented micro-skills.
- **Encoding Session Artifacts**: Never hardcode specific file paths, one-off variable names, or raw transcript quotes into skill instructions. Abstract them into general patterns.
- **Bloating Existing Skills**: When updating a skill, prune outdated or redundant lines so the skill stays concise and focused.
