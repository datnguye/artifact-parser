# 0003. Accept fields the models don't know

- Status: Accepted
- Date: 2026-12-05 (written down; in the code since the first release)

## Context

dbt's published schemas forbid extra fields, but real files have them: a dbt 1.11 `manifest.json` has macro `config` fields that the v12 schema leaves out. Strict models reject such a file with hundreds of errors.

## Decision

Where a schema forbids extra fields, the generated model uses `extra="ignore"`; the generator rewrites the strict setting on every run. Where a schema allows them, they are kept.

## Consequences

New fields in a dbt release don't break parsing. New values or types still can. A field missing from a strict schema is dropped silently.

## Revisit when

dbt's published schemas match what dbt writes.
