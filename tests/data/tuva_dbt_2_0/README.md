# Tuva manifest

A real, large `manifest.json`: 1,268 nodes and 134 unit tests, written by dbt 2.0.15 (OSS) on DuckDB.

It comes from `integration_tests/` in [tuva-health/tuva-core](https://github.com/tuva-health/tuva-core) at commit `599e953`, under the Apache License 2.0 (see `LICENSE`), like the packages it installs. 2 changes: a duplicate `description` key that dbt 2.0 rejects was removed from `normalized_layer_models.yml`, and local paths were replaced with `/repo`.

To rebuild it, run `dbt deps` and `dbt parse` in that folder, then compress `target/manifest.json` with `xz -9e`.
