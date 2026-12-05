# Parse dbt artifacts

Hand `parse` any supported artifact. It works out what it is and which version:

```python
import json
from artifact_parser import parse

with open("target/manifest.json") as file:
    manifest = parse(json.load(file))

print(type(manifest).__name__)  # ManifestV12
print(manifest.metadata.dbt_version)
```

If you know which file you have, use its own function. Your editor will thank you:

| File | Schema versions | Function |
|---|---|---|
| `manifest.json` | v1 to v12 | `parse_manifest` |
| `catalog.json` | v1 | `parse_catalog` |
| `run_results.json` | v1 to v6 | `parse_run_results` |
| `sources.json` | v1 to v3 | `parse_sources` |

```python
from artifact_parser.dbt import parse_manifest
```

To accept one version only, use `parse_manifest_v12` and friends from `artifact_parser.dbt.generated.parser`.

## Model classes

Import them from `generated.models`, for type hints or `isinstance`:

```python
from artifact_parser.dbt.generated.models.manifest.manifest_v12 import ManifestV12
```

## Errors

A file nobody recognises raises `UnknownArtifactError` instead of returning a half-filled object:

```python
from artifact_parser import UnknownArtifactError, parse

try:
    parse({"metadata": {"dbt_schema_version": "made-up/v99.json"}})
except UnknownArtifactError as error:
    print(error)
```

A recognised file with values that don't fit raises pydantic's `ValidationError`. Fields dbt added since the schema was published are fine.
