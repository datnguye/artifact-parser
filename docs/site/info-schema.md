# Information schema

dbt 2.0 can write its metadata as parquet tables: run it with `--generate-info-schema`. Reading them needs `pyarrow`:

```bash
pip install "artifact-parser[info-schema]"
```

```python
from artifact_parser.dbt_info_schema import parse_info_schema

info = parse_info_schema("target/info_schema/v1")

for model in info.dbt_models:
    print(model.unique_id, model.config)
```

- Each table is a list, named with an underscore: `dbt.models` is `dbt_models`, `dbt_rt.run_results` is `dbt_rt_run_results`.
- Columns that hold JSON arrive as dicts and lists.
- Missing tables are empty lists and missing columns are `None`.
- `dbt_internal.*` tables are skipped, because dbt may change them at any time.
- For plain dicts instead of models, use `load_info_schema`.
