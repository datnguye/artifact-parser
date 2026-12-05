# 0005. Find values in Rust, validate in pydantic

- Status: Accepted
- Date: 2026-12-05

## Context

`json.load` on a 70 MB manifest peaks at 455 MB before any model exists, so memory can only drop if the file isn't turned into Python objects at once. pydantic already validates in Rust, and its smart matching of 1,092 model classes would be hard to copy exactly.

## Decision

A small Rust module returns where each value sits in the file, using `jiter`, pydantic's own JSON parser. pydantic builds and checks every model. There is 1 wheel per platform, for Python 3.10 and newer.

## Consequences

Results can't drift from pydantic's. Building from source needs Rust, and releases build a wheel per platform. Validation rules in Rust are forbidden.

## Revisit when

Python's standard library can read part of a JSON file.
