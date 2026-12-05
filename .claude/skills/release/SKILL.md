---
name: release
description: Prepare a release - fold accepted proposals into the spec, pick the version from the commits, draft the notes. The user publishes the GitHub Release, which starts the upload to PyPI.
---

# Release

1. Be on a clean, current `main`. If not, stop and say why.
2. Check that every accepted proposal is in `docs/agentic/spec.md`, then delete the proposal. Keep `0000-template.md` and drafts.
3. Pick the version from the last tag and the commits since: `!` or `BREAKING` is major, `feat` is minor, anything else is patch.
4. Draft release notes in the scratchpad: what users notice, one line each. Breaking changes go first.
5. Run the `verify` skill and `uv build`.
6. Commit step 2 as `chore(release): <version>`.
7. Hand over: the user pushes `main` and publishes the GitHub Release with the tag `X.Y.Z` (no `v`). Never push or publish without a yes to that exact step.
