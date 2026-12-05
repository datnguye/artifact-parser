"""Parity tests: ``parse_file`` (Rust index) must match ``parse`` (plain Python)."""

import json
import tracemalloc
from pathlib import Path
from typing import Any

import pytest

from artifact_parser import parse
from artifact_parser._native import index_object
from artifact_parser.core.exceptions import UnknownArtifactError
from artifact_parser.dbt import parse_file
from artifact_parser.dbt.lazy_section import LazySection
from tests.conftest import CATALOG_V1_URL
from tests.conftest import DATA_DIR
from tests.conftest import TUVA_ENGINES
from tests.conftest import TUVA_FILES

TUVA = [f"tuva/{engine}/{name}" for engine in TUVA_ENGINES for name in TUVA_FILES]


@pytest.fixture(params=["catalog_v1", "manifest_v12", "run-results_v6", *TUVA])
def artifact_path(request: pytest.FixtureRequest) -> Path:
    """Each real dbt artifact sample."""
    if request.param.startswith("tuva/"):
        tuva_dir = request.getfixturevalue("tuva_dir")
        return tuva_dir / f"{request.param.removeprefix('tuva/')}.json"
    return DATA_DIR / f"{request.param}.json"


@pytest.fixture
def big_manifest(tmp_path: Path) -> Path:
    """The real manifest with its nodes repeated 100 times (~18 MB)."""
    manifest = json.loads((DATA_DIR / "manifest_v12.json").read_text())
    manifest["nodes"] = {
        f"{key}_{copy}": node
        for copy in range(100)
        for key, node in manifest["nodes"].items()
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    return path


def _plain(value: Any) -> Any:
    return dict(value) if isinstance(value, LazySection) else value


def test_every_field_matches_python_parse(artifact_path: Path) -> None:
    expected = parse(json.loads(artifact_path.read_text()))
    lazy = parse_file(artifact_path)
    for name in type(expected).model_fields:
        actual, wanted = _plain(getattr(lazy, name)), getattr(expected, name)
        assert actual == wanted, name
        assert repr(actual) == repr(wanted), name


def test_load_matches_python_parse(artifact_path: Path) -> None:
    expected = parse(json.loads(artifact_path.read_text()))
    loaded = parse_file(artifact_path).load()
    assert type(loaded) is type(expected)
    assert loaded == expected
    for unset in (False, True):
        assert loaded.model_dump_json(exclude_unset=unset) == expected.model_dump_json(
            exclude_unset=unset
        )


def test_section_is_a_mapping() -> None:
    nodes = parse_file(DATA_DIR / "manifest_v12.json").nodes
    key = "model.jaffle_shop.stg_products"
    assert key in nodes
    assert len(nodes) == 50
    assert nodes[key].resource_type == "model"
    assert nodes[key] is not nodes[key]
    with pytest.raises(KeyError):
        nodes["nope"]


def test_section_is_indexed_once() -> None:
    manifest = parse_file(DATA_DIR / "manifest_v12.json")
    assert manifest.nodes is manifest.nodes


def test_reading_one_node_stays_under_twice_the_file_size(big_manifest: Path) -> None:
    parse_file(DATA_DIR / "manifest_v12.json").nodes["model.jaffle_shop.orders"]
    tracemalloc.start()
    node = parse_file(big_manifest).nodes["model.jaffle_shop.orders_99"]
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert node.name == "orders"
    assert peak < 2 * big_manifest.stat().st_size


def test_missing_fields(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"metadata": {"dbt_schema_version": CATALOG_V1_URL}}))
    lazy = parse_file(path)
    assert lazy.errors is None
    with pytest.raises(AttributeError, match="'nodes' is not in the file"):
        _ = lazy.nodes
    with pytest.raises(AttributeError, match="no field 'nope'"):
        _ = lazy.nope


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("{}", UnknownArtifactError),
        ('{"metadata": null}', UnknownArtifactError),
        (
            '{"metadata": {"dbt_schema_version": "made-up/v99.json"}}',
            UnknownArtifactError,
        ),
        ("[1]", ValueError),
    ],
)
def test_unusable_file(tmp_path: Path, text: str, error: type[Exception]) -> None:
    path = tmp_path / "bad.json"
    path.write_text(text)
    with pytest.raises(error):
        parse_file(path)


@pytest.mark.parametrize("text", [b'{"a": ', b'{"a": 1', b'{"a" 1}', b'{"a": 1} x'])
def test_index_rejects_broken_json(text: bytes) -> None:
    with pytest.raises(ValueError, match="Invalid JSON"):
        index_object(text, 0, len(text))


def test_index_rejects_bad_span() -> None:
    with pytest.raises(ValueError, match="out of range"):
        index_object(b"{}", 0, 99)


def test_index_handles_escapes_nan_and_duplicates() -> None:
    text = b' {"\\u00e9": NaN, "a": 1, "a" : [2, {"b": "}"}]} '
    spans = index_object(text, 0, len(text))
    assert {key: text[slice(*span)] for key, span in spans.items()} == {
        "é": b"NaN",
        "a": b'[2, {"b": "}"}]',
    }
