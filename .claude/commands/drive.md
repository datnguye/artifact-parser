---
description: Loop an accepted proposal through delivery until it is ready to ship
argument-hint: <proposal path>
---
Use `/loop` (no interval) with this prompt:

Continue delivering $ARGUMENTS with the `deliver` skill from wherever it stands. End every round with this checklist, each line ✅ / ⬜ / ❌ and a short note:

- proposal accepted, spec delta applied
- tests written and seen failing
- code
- `task verify`
- `/lazy:lazy-review` applied
- `spec-reviewer` and `code-reviewer`: no open blocker or major
- committed

Then list open rows of `temp/review-ledger.md` and questions for the user. Stop at a ❌ that needs the user. When every line is ✅, stop the loop and ask before pushing.
