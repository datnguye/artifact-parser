# Big manifests

`json.load` alone can take several times a manifest's size in memory. `parse_file` only builds what you read:

```python
from artifact_parser.dbt import parse_file

manifest = parse_file("target/manifest.json")

for unique_id, node in manifest.nodes.items():
    print(unique_id, node.resource_type)
```

| 70 MB manifest, 20,000 nodes | Time | Memory |
|---|---|---|
| `parse(json.load(file))` | 0.8 s | 698 MB |
| `parse_file`, loop over every node | 0.4 s | 126 MB |
| `parse_file`, read 1 node | 0.2 s | 125 MB |

- Nodes are the same typed models that `parse` returns.
- A node is parsed again each time you look it up. Keep a reference if you need it twice.
- `manifest.load()` returns the regular `ManifestV12`, with everything in memory.
- It works for catalog, run results and sources files too.

More numbers, with real projects: [Performance](performance.md).
