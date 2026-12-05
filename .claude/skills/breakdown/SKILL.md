---
name: breakdown
description: Split an accepted proposal into 2-3 slices that people or agents can build in parallel without touching the same file. Use after a proposal is accepted and before /build. Writes the proposal's Work breakdown only.
---

# Breakdown

A slice owns files, not tasks. 2 slices never share a file, so their branches merge in any order.

1. List every file the change creates or edits, tracing the flow end to end.
2. Cut along the packages in `docs/agentic/spec.md` › Architecture. One slice is fine for a small change; say so.
3. Give every file one owner. A `src/` file and its test (`tests/<same folder>/test_<name>.py`) go together. `docs/agentic/` belongs to no slice.
4. Write the interface between slices under **Seams**: names, arguments, return values.
5. Run `task slice-guard -- <proposal>` until it passes, then show the table.

Each slice is built with `/build <proposal> --slice <name>` on its own branch `<id>-<slice>`.
