# 0004. Work spec first and test first

- Status: Accepted
- Date: 2026-12-05

## Context

Agents now write much of this code. They are fast, and happy to build the wrong thing quickly. Other packages (dbterd, dbt-docs, dbterd-vscode) depend on what this one does, including details no test here covered.

## Decision

- A behaviour change starts as a proposal that a person accepts. Code comes after the yes.
- A `src/` change comes with a contract change in `docs/agentic/` and a test change. `task spec-guard`, the Stop hook and CI check it. Regenerated files are exempt.
- Tests are written first and seen failing. Coverage stays at 100%.
- Commits are one-line conventional commits.

## Consequences

Small fixes the spec already covers need the `no-spec-change` label on their pull request. Nothing is built from a chat message alone.

## Revisit when

Proposals are routinely accepted without being read.
