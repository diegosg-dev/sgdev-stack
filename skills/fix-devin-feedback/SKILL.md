---
name: fix-devin-feedback
description: After opening or pushing a PR, wait for the "Devin check" comment, fix every item it lists plus unresolved Devin Review findings, push to the same branch, and repeat until it says "Safe to merge".
---

# Fix Devin feedback (automatic loop)

Use this right after you open a PR or push to one, and whenever Diego says "fix the Devin feedback".
The green "Devin Review" check on GitHub only means the review finished. It is NOT a verdict. Never tell Diego a PR passed review because of that check. The only verdict is the latest comment headed **Devin check**.

## Loop (at most 4 rounds)

1. Find the PR for the current branch: `gh pr view --json number,url,headRefName,headRefOid,commits`.
   Note the time of the latest commit on the branch (last entry of `commits`, `committedDate`).
2. Wait for the verdict on THIS push:
   - Every 2 minutes, run `gh pr view --json comments` and look for the newest comment whose body starts with or contains the heading **Devin check** and whose `createdAt` is later than the latest commit time.
   - Keep waiting up to 45 minutes. While waiting, tell Diego once: "Waiting for Devin's check on this push."
   - If nothing arrives in 45 minutes, tell Diego "Devin's check hasn't arrived yet" and stop.
3. Read the verdict:
   - If it says **Safe to merge**: tell Diego "Devin says safe to merge" with the PR link, and stop. Do not merge yourself.
   - If it says **Needs changes**: continue.
4. Read every other piece of feedback too: `gh api repos/{owner}/{repo}/pulls/{number}/comments` (inline Devin Review findings) and fix any that are unresolved.
5. Fix EVERY numbered item in the latest Devin check, in order, starting with the ones marked as blocking merge. Frontend files (dashboard/web, `.tsx`) count too; do not skip an item because it is in a different part of the code. Do not change anything unrelated.
6. Before pushing, run `corepack pnpm verify` and `bash -n bootstrap/install.sh && shellcheck bootstrap/install.sh`, and fix anything that fails.
7. Commit with a message that lists each item number you fixed, and push to the SAME branch (never open a new PR, never push to main).
8. Go back to step 1 for the next round.

## Reporting to Diego

At the end, reply in plain words: the final verdict, one line per item you fixed, and any item you could not fix and why. If 4 rounds pass without "Safe to merge", stop and tell Diego which items keep coming back.
