<div style="display: flex; align-items: center; justify-content: space-between;">
  <div>
    <h1 style="margin: 0;">artifact-parser</h1>
    <p style="margin: 0;">Turn data-tool JSON artifacts into typed, validated Python objects</p>
  </div>
  <img src="docs/assets/logo.svg" alt="artifact-parser logo" width="270" height="60">
</div>

[![PyPI version](https://badge.fury.io/py/artifact-parser.svg)](https://pypi.org/project/artifact-parser/)
![python-lib](https://img.shields.io/badge/Library-Python-FFCE3E?labelColor=14354C&logo=python&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![python](https://img.shields.io/badge/Python-3.10|3.11|3.12|3.13-3776AB.svg?style=flat&logo=python&logoColor=white)](https://www.python.org)
[![CI](https://github.com/datnguye/artifact-parser/actions/workflows/ci.yml/badge.svg)](https://github.com/datnguye/artifact-parser/actions/workflows/ci.yml)
[![coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg?style=flat&logo=pytest&logoColor=white)](https://github.com/datnguye/artifact-parser/actions/workflows/ci.yml)

[![artifact-parser stars](https://img.shields.io/github/stars/datnguye/artifact-parser.svg?logo=github&style=for-the-badge&label=Star%20this%20repo)](https://github.com/datnguye/artifact-parser)
[![buy me a coffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?logo=buy-me-a-coffee&logoColor=white&labelColor=ff813f&style=for-the-badge)](https://www.buymeacoffee.com/datnguye)

Point it at a file dbt wrote and get back a typed, validated Python object. No key-spelunking, no guessing which schema version you're holding.

## Install

```bash
pip install artifact-parser
```

## Use

```python
import json
from artifact_parser import parse

with open("target/manifest.json") as file:
    manifest = parse(json.load(file))

print(manifest.metadata.dbt_version)
```

It reads manifests, catalogs, run results and sources from dbt 1 and 2. Is your manifest huge? Read it a node at a time:

```python
from artifact_parser.dbt import parse_file

for node in parse_file("target/manifest.json").nodes.values():
    print(node.name)
```

## Learn more

- [User guide](https://github.com/datnguye/artifact-parser/blob/main/docs/site/index.md)
- [Upgrade to 2.0](https://github.com/datnguye/artifact-parser/blob/main/docs/site/upgrade-2.0.md)
- [Contributing](https://github.com/datnguye/artifact-parser/blob/main/CONTRIBUTING.md)

## Support

If this saved you from hand-spelunking a `manifest.json`, consider fuelling the
next release:

- ☕ [Buy me a coffee](https://www.buymeacoffee.com/datnguye)

[![buy me a coffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?logo=buy-me-a-coffee&logoColor=white&labelColor=ff813f&style=for-the-badge)](https://www.buymeacoffee.com/datnguye)
