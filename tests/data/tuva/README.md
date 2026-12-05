# Tuva artifacts

Real artifacts from a large open-source dbt project: [tuva-core](https://github.com/tuva-health/tuva-core)'s `integration_tests` project at commit `599e953`, built on DuckDB with its small synthetic dataset. It is Apache-2.0 licensed (see `LICENSE`), like the packages it installs.

| Folder | dbt | Files |
|---|---|---|
| `dbt_1/` | 1.12.8 | `manifest`, `catalog`, `run_results`, `sources` (JSON, xz-compressed) |
| `dbt_2/` | 2.0.15 (OSS) | the same, plus `info_schema/v1/` (parquet) |

Each manifest has 1,268 nodes and 134 unit tests. The builds passed every model, test and seed.

**Changes:** a duplicate `description` key that dbt 2.0 rejects was removed from `normalized_layer_models.yml`, and local paths were replaced with `/repo`.

**Rebuild:** in `integration_tests/`, with a DuckDB profile and `TUVA_DUCKDB_PATH` set:

```bash
dbt deps
dbt build                                        # dbt 1: then `dbt docs generate`
dbt build --write-catalog --generate-info-schema  # dbt 2
dbt source freshness
xz -9e target/*.json
```
