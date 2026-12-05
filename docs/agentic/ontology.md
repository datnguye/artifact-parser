# Ontology

One vocabulary for the spec, the code and the docs. If a word isn't here, it isn't a concept yet: propose it first.

## Concepts

| Term | Identifier | Definition |
|---|---|---|
| Artifact | `artifact` | A file a data tool writes about its own run or project, as a dict |
| Artifact model | `BaseArtifactModel` | The typed pydantic model of one artifact version |
| Plugin | `ArtifactParser` | Owns one family of artifacts: recognises them and parses them |
| Registry | `ParserRegistry`, `registry` | Holds the plugins and picks the one for an artifact |
| Schema version | `dbt_schema_version`, `schema_version` | What an artifact says about its own layout |
| Version map | `ArtifactTypes` | From a dbt schema version to its artifact model |
| Lazy artifact | `LazyArtifact`, `parse_file` | An artifact file whose fields are parsed when read |
| Lazy section | `LazySection` | 1 field of a lazy artifact that maps keys to values |
| Native module | `_native` | The Rust code that finds values in a JSON file |
| Information schema | `InfoSchemaV1` | The parquet tables dbt 2.0 writes about a project |
| Snapshot | `info_schema_v1.json` | The committed column layout the info-schema models are generated from |
| Generated code | `generated/` | Files codegen writes; never edited by hand |

## Retired terms

`task check` keeps these out of `src/`.

| Retired | Use instead |
|---|---|
