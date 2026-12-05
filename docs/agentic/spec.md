# artifact-parser: product spec

A Python library that turns the artifacts data tools write into typed, validated pydantic models. You hand it a blob, it tells you what the blob is. It describes what the package does; how and why live in `CLAUDE.md` and `decisions/`.

- Package `artifact-parser`, Python 3.10 and newer; needs `pydantic` 2.2 or newer
- Words: [ontology](ontology.md). Reasons: [decisions](decisions/README.md)

## Architecture

| Part | Does | May import |
|---|---|---|
| `artifact_parser.core` | The framework: base model, plugin contract, registry, exceptions | nothing else from the package |
| `artifact_parser.dbt` | Plugin for dbt's JSON artifacts | `core`, `_native` |
| `artifact_parser.dbt_info_schema` | Plugin for dbt 2.0's parquet information schema | `core` |
| `artifact_parser._native` | Finds where values sit in a JSON file, in Rust | nothing |
| `codegen` | Maintainer CLI that writes the generated models | anything |

`task check` enforces the last column.

## Parsing anything

- `artifact_parser.parse(artifact)` takes a dict, as `json.load` gives it, and returns the typed model of the first registered plugin that recognises it, in registration order. `dbt` registers first, then `dbt_info_schema`.
- If no plugin recognises it, `UnknownArtifactError` names the plugins tried.
- A plugin implements `name`, `can_parse(artifact)` and `parse(artifact)`. Registering a name twice raises `ParserRegistrationError`; looking up or removing an unknown name raises `UnknownArtifactError`.
- `import artifact_parser` works while a plugin's generated code is missing: it warns, and that plugin is not registered.
- Importing the package loads no dbt JSON models and no `pyarrow`. They load on first use.
- Every exception the package raises itself is an `ArtifactParserError`, except the Python errors listed for `parse_file`. Data that doesn't fit its model raises pydantic's `ValidationError`.

## dbt JSON artifacts

| Artifact | Schema versions |
|---|---|
| catalog | v1 |
| manifest | v1 to v12 |
| run-results | v1 to v6 |
| sources | v1 to v3 |

- The version comes from `metadata.dbt_schema_version`, a text value. Without it, or with an unknown one, parsing raises `UnknownArtifactError`.
- `parse_catalog`, `parse_manifest`, `parse_run_results` and `parse_sources` accept any version of their own artifact and reject the others.
- `parse_<artifact>_v<N>` accepts exactly that version.
- The first 4 functions come from `artifact_parser.dbt`, the version-pinned ones from `artifact_parser.dbt.generated.parser`. Model classes come from `artifact_parser.dbt.generated.models`.
- Fields the schema doesn't know are never an error. They are dropped, except where dbt's schema allows extra keys, such as a node's `config`, where they are kept ([decision 0003](decisions/0003-ignore-unknown-fields.md)).
- `parse_file(path)`, from `artifact_parser.dbt`, opens an artifact file as a lazy artifact with the same fields as its model. Values are parsed when read and not cached.
  - A field that maps keys to values, such as `nodes`, is a read-only mapping that parses 1 value per lookup. Other fields, such as `metadata`, are the same as in the model.
  - `load()` returns the regular model.
  - Reading an unknown field, or a required field the file lacks, raises `AttributeError`. A file that isn't a JSON object raises `ValueError`. Unknown schema versions raise `UnknownArtifactError`.
- Manifests written by dbt 2.0 parse as v12. A macro language the schema doesn't know is kept as text. A unit test's `checksum` is text or an object, as written.

## dbt information schema

- `load_info_schema(path)` reads a `target/info_schema/v1` folder into `{"dbt.models": [row, ...], ...}`. It reads the `dbt.*` and `dbt_rt.*` tables and skips `dbt_internal.*`.
- `parse_info_schema(path)` loads the folder and returns an `InfoSchemaV1`, with one list per table (`dbt.models` becomes `dbt_models`).
- The version is `schema_version` in the first `dbt.project` row. An unknown or missing one raises `UnknownArtifactError`.
- Missing tables are empty lists, missing columns are `None`, unknown columns are dropped.
- Columns holding JSON text are decoded, also when dbt encoded them twice. Text that isn't JSON is kept as it is.
- Reading files needs the `info-schema` extra. Without it the functions raise `OptionalDependencyError`; parsing tables already in memory still works.

## Codegen

- `codegen dbt [artifact] [versions...]` downloads dbt's published schemas and writes the models, the version map and the `parse_*` functions. `--skip-download` uses the committed schemas. `--discover` first looks for newly published versions.
- `codegen dbt-info-schema` writes the info-schema models from a committed column snapshot. `--snapshot-from <folder>` refreshes the snapshot from a real dbt run.
- Everything under a `generated/` folder can be deleted and rebuilt ([decision 0002](decisions/0002-generated-code.md)).

## Packaging

| Extra | Adds |
|---|---|
| `dbt` | nothing extra today; names the plugin |
| `info-schema` | `pyarrow` |
| `codegen` | the codegen CLI's dependencies |

Prebuilt wheels cover Linux (glibc and musl) and macOS on Intel and ARM, and 64-bit Intel Windows. Installing anywhere else needs a Rust toolchain.
