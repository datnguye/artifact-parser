# Code practices

Reviewers walk every item and say whether it holds. Each one was learned the hard way; a review finding that teaches something new is added here.

## Facts

1. **Measure real files first.** Anything that depends on how dbt writes a file rests on a file dbt really wrote, recorded in the proposal's Verified facts. dbt 2.0 says manifest v12 and then breaks it.
2. **Measure speed and memory at real size.** A 1 MB manifest hides what a 70 MB one shows.

## Compatibility

3. **Run the downstream suites** (dbterd, dbt-docs, dbterd-vscode) against a built wheel when models, imports or packaging change. dbterd changes the generated models at runtime.
4. **Same input, same output.** A faster path is compared with the old one on real artifacts: values, types and JSON.

## Generated code

5. **Fix the generator, not its output.** Regenerate and commit both.
6. **Cover every schema version,** not only the newest one.

## Tests

7. **See it fail first,** for the reason you expect.
8. **No empty passes.** A test that skips or swallows the interesting case proves nothing. Assert that the input reached the code.
9. **Fixtures are shared** through `tests/conftest.py`.

## Lean

10. **Delete what stopped being read:** parameters, exports, fixtures, docs.
11. **No speculative options.** One caller needs no abstraction.
