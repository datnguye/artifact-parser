---
description: Final checks and a one-line conventional commit; push only on a yes
argument-hint: [commit subject]
---
1. Run the `verify` skill. Stop if anything fails.
2. Commit with one conventional line: "$ARGUMENTS" if given, else write one.
3. Show `git log --oneline -3` and ask whether to push. Push only on an explicit yes.
