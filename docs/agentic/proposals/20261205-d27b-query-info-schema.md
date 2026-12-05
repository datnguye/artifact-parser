# 20261205-d27b. Read the information schema without loading it all

- Status: Draft
- Author: Dat Nguyen, with Claude Code
- Spec sections touched: dbt information schema

## Problem

A big dbt 2.0 project writes big parquet tables. Reading 1 model still loads every row of every public table.

## Verified facts

- `load_info_schema` reads each `dbt.*` and `dbt_rt.*` table in full and turns every row into a dict. `parse_info_schema` then builds a model for every row.
- Parquet can be read by column and by row group, so loading less is possible.
- Not measured yet: time and memory on a large project. The committed samples hold about 2,000 rows. Measure this before accepting.

## Proposal

Let callers read 1 table, or some of its rows and columns, as typed rows. 2 ways to do it:

1. Read only the requested tables and columns with `pyarrow`, which the `info-schema` extra already installs.
2. Expose the tables as DuckDB relations to query with SQL. That adds a dependency, and a relation is not an artifact model, so it needs a second plugin contract.

Start with 1. Choose 2 only if measurements show 1 isn't enough.

## Mockup

To write before acceptance.

## Spec delta

To write before acceptance.

## Tests

To write before acceptance.

## Work breakdown

| Slice | Owner | Paths | After |
|---|---|---|---|

**Seams:**

## Out of scope

- Turning parquet tables back into the JSON artifacts' shape. The `dbt_info_schema` plugin replaced that idea.

## Open questions

- Who needs this first: dbterd, dbt-docs or someone else?
