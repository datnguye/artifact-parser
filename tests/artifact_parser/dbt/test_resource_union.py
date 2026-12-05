"""Matching on ``resource_type`` must give the plain union's result."""

import json
import subprocess
import sys
from typing import Literal
from typing import get_args

import pytest
from pydantic import TypeAdapter

from artifact_parser.core.base import BaseArtifactModel
from artifact_parser.dbt.generated.version_map import ArtifactTypes
from artifact_parser.dbt.resource_union import ResourceUnion
from tests.conftest import DATA_DIR

MANIFEST = DATA_DIR / "manifest_v12.json"
MODERN = {"MANIFEST_V9", "MANIFEST_V10", "MANIFEST_V11", "MANIFEST_V12"}
MANIFEST_TYPES = [kind for kind in ArtifactTypes if kind.name.startswith("MANIFEST")]


class _Strict(BaseArtifactModel):
    resource_type: Literal["model"]


class _Lenient(BaseArtifactModel):
    """Mimics dbterd, which widens enum fields to ``str`` at runtime."""

    resource_type: str


def test_lenient_member_falls_back_to_plain_union() -> None:
    adapter = TypeAdapter(ResourceUnion[_Strict | _Lenient])
    assert isinstance(adapter.validate_python({"resource_type": "new"}), _Lenient)


class _Untagged(BaseArtifactModel):
    name: str


def test_member_without_resource_type_falls_back_to_plain_union() -> None:
    adapter = TypeAdapter(ResourceUnion[_Strict | _Untagged])
    assert isinstance(adapter.validate_python({"name": "x"}), _Untagged)


PATCH_MODELS = """
import json, sys
from typing import get_args
from artifact_parser import parse
from artifact_parser.dbt import parse_file
from artifact_parser.dbt.generated.models.manifest.manifest_v12 import ManifestV12

source, changed = sys.argv[1:]
key = "model.jaffle_shop.orders"
parse_file(source).nodes[key]
union = get_args(ManifestV12.model_fields["nodes"].annotation)[1].__origin__
for model in get_args(union):
    model.model_fields["resource_type"].annotation = str
    model.model_rebuild(force=True)
ManifestV12.model_rebuild(force=True)

manifest = json.load(open(source))
manifest["nodes"][key]["resource_type"] = "new"
json.dump(manifest, open(changed, "w"))
assert parse(manifest).nodes[key].resource_type == "new"
assert parse_file(changed).nodes[key].resource_type == "new"
"""


def test_models_changed_at_runtime_still_work(tmp_path) -> None:
    """dbterd does this. It runs in its own process to leave the models alone."""
    command = [sys.executable, "-c", PATCH_MODELS, MANIFEST, tmp_path / "m.json"]
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def _with_legacy_fields(node: dict) -> dict:
    """Add the fields manifests before v9 required, so every version accepts it."""
    refs = [[ref["name"]] for ref in node.get("refs", [])]
    legacy = {"raw_sql": "select 1", "root_path": "/", "created_at": 1}
    return {**node, **legacy, "compiled": True, "language": "sql", "refs": refs}


@pytest.mark.parametrize("kind", MANIFEST_TYPES, ids=lambda kind: kind.name)
def test_matches_plain_union(kind: ArtifactTypes) -> None:
    annotation = kind.value.model_class.model_fields["nodes"].annotation
    tagged = get_args(annotation)[1]
    fast, plain = TypeAdapter(tagged), TypeAdapter(tagged.__origin__)
    for node in json.loads(MANIFEST.read_text())["nodes"].values():
        if kind.name not in MODERN:
            node = _with_legacy_fields(node)
        actual, wanted = fast.validate_python(node), plain.validate_python(node)
        assert type(actual) is type(wanted)
        assert actual == wanted
