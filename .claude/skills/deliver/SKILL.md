---
name: deliver
description: Build an accepted proposal end to end - failing tests first, then code, checks, reviews and a commit. Use after a proposal is accepted, or for a fix whose behaviour the spec already describes.
---

# Deliver

1. **Check the yes.** The proposal says `Status: Accepted`, set only after the user said so. If it is a Draft, stop and ask. If the spec doesn't describe the behaviour and there is no proposal, run `spec-change` first.
2. **Apply the contract:** the proposal's spec delta, ontology terms and decisions. With `--slice <name>`, edit only that slice's paths and leave the contract alone.
3. **Tests first.** Write the proposal's tests and run them. They must fail for the reason you expect. Show that output.
4. **Implement** the smallest change that passes, following `docs/agentic/practices/code.md`. Generated files change through their generator.
5. Run the `verify` skill until it passes.
6. Run `/review`, fix every open blocker and major, and repeat until none is open.
7. Commit with one conventional line. Push only when the user asks.

Report what changed, the tests that prove it, and the check results.
