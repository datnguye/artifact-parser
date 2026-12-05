# 20261205-ecf8. Parse big manifests without the memory bill

- Status: Accepted
- Author: Dat Nguyen, with Claude Code
- Spec sections touched: Architecture, Parsing anything, dbt JSON artifacts, Packaging

## Problem

"Rust is still valid for big manifests, for speed, and I need memory minimized when using this package." A large project's `manifest.json` becomes several times its size in memory before anyone reads a single node. And a manifest written by dbt 2.0 doesn't parse at all.

## Verified facts

Measured on an Apple silicon Mac with Python 3.13. The big manifest is the jaffle_shop sample with its nodes repeated: 70 MB, 20,000 nodes.

**Today**

- `parse(json.load(file))` takes 2.0 s and peaks at 760 MB. `json.load` alone peaks at 455 MB, so no change behind `parse(dict)` can fix the memory.
- `import artifact_parser` takes 460 ms and 111 MB, because it loads every dbt version and `pyarrow`. Manifest v12 alone needs 47 MB.
- pydantic tries every node type on every node. All 12 manifest versions require a `resource_type` with fixed values, which is enough to pick the right one.
- dbt 2.0.15 (from PyPI), building `tests/data/info_schema_project/`, writes a manifest that says v12 and fails on 2 fields: a macro's `supported_languages` contains `javascript`, and a unit test's `checksum` is an object. Its `run_results.json` parses.

**Prototype** (a git stash on this machine, not in this branch)

| 70 MB manifest | Time | Peak memory |
|---|---|---|
| `parse_file`, read 1 node | 0.16 s | 125 MB |
| `parse_file`, loop over every node | 0.4 s | 126 MB |
| `parse_file(...).load()` | 0.6 s | 638 MB |
| `parse(json.load(file))` | 0.8 s | 698 MB |

- Importing takes 63 ms and 36 MB, in a clean install without `pyarrow`.
- Results equal today's on the real catalog, manifest and run-results samples: values, types and JSON.
- The suites of dbterd (706 tests), dbt-docs (508) and dbterd-vscode (248) pass. dbterd found 1 bug: it changes the generated models at runtime, so node matching must fall back to the plain union when a `resource_type` accepts any text.
- Not built yet: the dbt 2.0 fix. Not tested yet: Linux and Windows wheels, dbt Fusion's JSON files.

## Proposal

1. **`parse_file(path)`** opens a dbt JSON artifact as a **lazy artifact**. A small Rust module notes where each value sits in the file; pydantic still builds and checks every model, only when you read it.
2. **Lighter import.** The dbt JSON models and `pyarrow` load on first use.
3. **Faster nodes.** Manifest nodes are matched on `resource_type`. `parse` gets this too.
4. **dbt 2.0 manifests parse.** A macro language the schema doesn't know stays as text, and a unit test's `checksum` may be an object.
5. **Wheels.** `pip install` gets a prebuilt wheel on Linux (glibc and musl) and macOS, Intel and ARM, and on 64-bit Windows. Other platforms need Rust to install.

## Mockup

Open [`20261205-ecf8-parse-big-manifests.html`](20261205-ecf8-parse-big-manifests.html) in a browser. In short:

```python
from artifact_parser.dbt import parse_file

manifest = parse_file("target/manifest.json")
manifest.nodes["model.jaffle_shop.orders"]  # 1 typed node, nothing else
for node in manifest.nodes.values():  # 1 node in memory at a time
    ...
manifest.load()  # the regular ManifestV12
```

## Spec delta

**dbt JSON artifacts**, added:

> - `parse_file(path)` opens an artifact file as a lazy artifact with the same fields as its model. Values are parsed when read and not cached.
> - A field that maps keys to values, such as `nodes`, is a read-only mapping that parses 1 value per lookup. Other fields, such as `metadata`, are the same as in the model.
> - `load()` returns the regular model.
> - Reading an unknown field, or a required field the file lacks, raises `AttributeError`. A file that isn't a JSON object raises `ValueError`. Unknown schema versions raise `UnknownArtifactError`.
> - Manifests written by dbt 2.0 parse as v12. A macro language the schema doesn't know is kept as text. A unit test's `checksum` is text or an object, as written.

**Parsing anything**, added:

> - Importing the package loads no dbt JSON models and no `pyarrow`. They load on first use.
> - Every exception the package raises itself is an `ArtifactParserError`, except the Python errors listed for `parse_file`.

**dbt JSON artifacts**, the import-path sentence gains:

> Model classes come from `artifact_parser.dbt.generated.models`.

**Architecture**, a new row, and `artifact_parser.dbt` may import `core` and `_native`:

> | `artifact_parser._native` | Finds where values sit in a JSON file, in Rust | nothing |

**Packaging**, added:

> Prebuilt wheels cover Linux (glibc and musl) and macOS on Intel and ARM, and 64-bit Intel Windows. Installing anywhere else needs a Rust toolchain.

**Ontology:** Lazy artifact (`LazyArtifact`), Lazy section (`LazySection`), Native module (`_native`).

**Decision 0005:** find values in Rust, validate in pydantic. Rejected: a full Rust validator, which would have to copy pydantic's rules exactly for 1,092 model classes.

## Tests

Written first. All 123 tests from before this proposal stay unchanged.

| File | Proves |
|---|---|
| `tests/artifact_parser/dbt/test_lazy_artifact.py` | Every field, and `load()`, equals Python's `parse` on each real artifact: values, types and JSON. Each error in the mockup |
| same file | Reading 1 node from an 18 MB manifest allocates less than 2 times the file size |
| `tests/artifact_parser/dbt/test_resource_union.py` | For all 12 manifest versions, matching gives the plain union's result. Models changed at runtime still work |
| `tests/artifact_parser/dbt/test_dbt2.py` | Real dbt 2.0 manifest and run-results files, from dbt OSS and Fusion, parse with `parse` and `parse_file`. `javascript` and the `checksum` object come back exactly as in the mockup |
| `tests/artifact_parser/test_import_cost.py` | Importing loads no dbt JSON models and no `pyarrow` |
| `tests/harness/test_check.py`, `test_spec_guard.py` | `dbt` may import `_native`, `core` may not; `rust/` needs a contract change like `src/` |

Before shipping: the 3 downstream suites on a built wheel, and a TestPyPI release that installs on Linux, macOS and Windows.

## Work breakdown

Filled by `/breakdown` after acceptance.

| Slice | Owner | Paths | After |
|---|---|---|---|

**Seams:**

## Out of scope

- Lower memory for `parse(dict)`, which starts with the whole file already in memory.
- Lower memory for the parquet information schema.
- Changing dbterd to use `parse_file`. It gets faster parsing as it is, and nearly the same memory.
- A Rust API for other Rust projects.

## Decisions

- **Version (2026-12-05):** ships as 2.0.0. Model classes can no longer be imported from `generated.parser` or `generated.version_map`, only from `generated.models`. None of the 3 downstream packages does that. The JSON schema and error text for nodes change too. The aliases such as `ManifestTypes` exist for type checkers only, so `typing.get_type_hints` on a `parse_*` function fails. pydantic 2.2 is the new minimum.

## Open questions

None.
