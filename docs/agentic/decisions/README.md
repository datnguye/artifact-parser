# Decisions

Why the package is built this way. A change that contradicts an accepted decision adds a new one that replaces it. Copy `0000-template.md`.

| # | Decision | Status |
|---|---|---|
| [0001](0001-plugins.md) | Each artifact family is a plugin behind one registry | Accepted |
| [0002](0002-generated-code.md) | Models are generated, committed and never edited by hand | Accepted |
| [0003](0003-ignore-unknown-fields.md) | Models accept fields they don't know | Accepted |
| [0004](0004-quality-gates.md) | Spec first, test first, 100% coverage | Accepted |
| [0005](0005-native-index.md) | Find values in Rust, validate in pydantic | Accepted |
