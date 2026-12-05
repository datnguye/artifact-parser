# Upgrade to 2.0

Most code needs no change. `parse` and the `parse_*` functions work as before, only faster, and manifests from dbt 2.0 now parse.

| If you | Then |
|---|---|
| Import model classes from `generated.parser` or `generated.version_map` | Import them from [`generated.models`](parsing.md#model-classes) |
| Use aliases such as `ManifestTypes` at runtime | They are for type checkers only now |
| Use pydantic older than 2.2 | Upgrade it |
| Check node validation errors or the models' JSON schema | Expect them to look different |
| Install on something other than Linux, macOS or 64-bit Intel Windows | Install [Rust](https://rustup.rs/) first |
