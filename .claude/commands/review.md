---
description: Review the current change against the contract and for code quality
argument-hint: [base ref, default HEAD]
---
Every round of a change shares one ledger, `temp/review-ledger.md` (gitignored), so a round starts from what the last one found.

1. Open the ledger. If its `Base:` is another commit than `git rev-parse --short <base>`, rename it to `temp/review-ledger.<its base>.md`. If there is none, start one with `Base:`, `Round: 0` and the columns `Id | Round | Reviewer | Rank | Where | Finding | Fix | Status`.
2. Run `spec-reviewer` and `code-reviewer` in parallel with the base (`$ARGUMENTS`, or `HEAD`) and the ledger path. Run `/lazy:lazy-review` on the same diff.
3. Update the ledger: raise `Round:`, mark confirmed fixes `fixed (round N)`, add new findings as `open`, without duplicates.
4. Report the open rows ranked blocker, major, minor, what this round closed, and each verdict. Don't fix anything here.

A row is closed by the next round, or marked `dropped: <reason>` when fixing it would break the spec. The loop ends when no blocker or major is open.
