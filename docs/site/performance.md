# Performance: 1.1.0 vs 2.0.0

Measured on 5 December 2026, on an Apple M4 (10 cores) with Python 3.13 and pydantic 2.14.4. Each number is the best of 7 runs, each in a fresh process. Memory is the process's peak, Python itself included. The machine was running other apps, so read small gaps as noise.

## The package

"Loop" means parsing the file, then reading every node's name.

| File | 1.1.0 `parse` | 2.0.0 `parse` | 2.0.0 `parse_file` |
|---|---|---|---|
| Cal-ITP, 15 MB, dbt 1.10 | 0.86 s, 202 MB | 0.35 s, 162 MB | **0.24 s, 69 MB** |
| Tuva, 13 MB, dbt 1.12 | fails | 0.31 s, 141 MB | **0.24 s, 65 MB** |
| Synthetic, 70 MB, 20,000 nodes | 2.63 s, 738 MB | 1.21 s, 698 MB | **0.54 s, 126 MB** |
| `import artifact_parser` only | 0.54 s, 91 MB | 0.09 s, 36 MB | |

- `parse` is about twice as fast. Its memory hardly moves, because `json.load` builds the whole file in memory first.
- `parse_file` is where the memory goes down: about a sixth of what `parse` needs on the 70 MB file.
- 1.1.0 rejects Tuva's manifest: dbt 1.12 lists `javascript` as a macro language, which the published schema doesn't know. 2.0.0 keeps it as text.

## Tools that use it

The same commands with `artifact-parser` 1.1.0 and 2.0.0 installed, nothing else changed. These tools call `parse`, so they get the speed but not the memory savings.

| Command | 1.1.0 | 2.0.0 |
|---|---|---|
| `dbterd run`, jaffle_shop, 1 MB | 1.47 s, 213 MB | 1.47 s, 213 MB |
| `dbterd run`, Cal-ITP, 15 MB | 2.01 s, 356 MB | 1.89 s, 356 MB |
| `dbterd run`, Tuva, 13 MB | 1.94 s, 305 MB | 1.82 s, 305 MB |
| `dbterd run`, synthetic, 70 MB | 4.75 s, 858 MB | **3.50 s**, 863 MB |
| `dbdocs generate`, Cal-ITP, 15 MB | 16.69 s, 438 MB | 16.79 s, 438 MB |
| `dbdocs generate`, Tuva, 13 MB | 8.47 s, 357 MB | 8.08 s, 356 MB |

Their test suites pass on both versions: dbterd 706, dbt-docs 508, dbterd-vscode 248.

## The files

- **Cal-ITP:** the `manifest.json` and `catalog.json` that California's [Cal-ITP](https://dbt-docs.dds.dot.ca.gov/) data project publishes: 997 nodes and 1,040 disabled ones.
- **Tuva:** [tuva-core](https://github.com/tuva-health/tuva-core)'s integration project, built on DuckDB with dbt 1.12.8: 1,250 nodes, models, tests and seeds all passing.
- **Synthetic:** the jaffle_shop manifest from `tests/data/`, its nodes repeated 400 times.

## Run it yourself

Pass `parse` or `file` and a manifest path, and compare the time and peak memory your system reports (`/usr/bin/time -l` on macOS, `-v` on Linux):

```python
import json
import sys

mode, path = sys.argv[1:3]
if mode == "parse":
    from artifact_parser import parse

    with open(path) as file:
        nodes = parse(json.load(file)).nodes.values()
else:
    from artifact_parser.dbt import parse_file

    nodes = parse_file(path).nodes.values()
for node in nodes:
    node.name
```
