---
name: verify
description: Run every check this repo has (lint, layering, tests at 100% coverage, spec-guard) and fix failures until all pass. Use before calling any change done.
---

# Verify

Run `task verify`. It stops at the first failure:

1. `task lint`: ruff format and lint
2. `task check`: layering, retired terms, proposal names
3. `task test`: the suite at 100% coverage
4. `task spec-guard`: code moves with its contract and tests

If the generator or its inputs changed, run `task codegen:regen` first and commit the result.

Fix causes, not symptoms. Change a test only when the test is wrong, and never lower the coverage bar. For an uncovered branch, first ask whether it can happen; delete it if not.
