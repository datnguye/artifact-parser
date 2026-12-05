# 0001. Make each artifact family a plugin

- Status: Accepted
- Date: 2026-12-05 (written down; in the code since the first release)

## Context

Users hold a blob and don't always know which tool or version wrote it. New artifact families keep arriving, dbt's parquet information schema being the latest.

## Decision

`core` knows nothing about any tool. Each family lives in its own package behind `ArtifactParser` and registers itself when imported. Plugins don't import each other.

## Consequences

Adding a family touches its own folder and one import. Sharing code between plugins means moving it to `core`.

## Revisit when

2 plugins need the same tool-specific code.
