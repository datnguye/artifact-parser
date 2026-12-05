# 0002. Generate and commit the models

- Status: Accepted
- Date: 2026-12-05 (written down; in the code since the first release)

## Context

dbt publishes a JSON schema per artifact version, and the models run to tens of thousands of lines. Nobody should type those, or review them by eye.

## Decision

Codegen writes everything under `generated/` from committed schemas. Changes go into the generator, its templates or its inputs. CI fails if a fresh run differs from what is committed.

## Consequences

A new dbt version is a regeneration. Editing a generated file is forbidden; the next run would undo it anyway.

## Revisit when

dbt ships official typed models.
