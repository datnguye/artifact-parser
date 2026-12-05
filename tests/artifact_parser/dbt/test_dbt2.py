"""dbt 2.0 says manifest v12 but writes 2 fields differently. Both must survive."""

import json
from pathlib import Path

import pytest

from artifact_parser import parse
from artifact_parser.core.base import BaseArtifactModel
from artifact_parser.dbt import parse_file
from tests.conftest import DATA_DIR

MACRO = "macro.dbt.materialization_function_default"
UNIT_TEST = "unit_test.info_schema_project.orders.orders_keep_amount"


@pytest.fixture(params=["dbt_2_0_oss", "dbt_2_0_fusion"])
def target(request: pytest.FixtureRequest) -> Path:
    """The JSON files each dbt 2.0 engine wrote for the same project."""
    return DATA_DIR / request.param


def _parse(path: Path) -> BaseArtifactModel:
    return parse(json.loads(path.read_text()))


def _load(path: Path) -> BaseArtifactModel:
    return parse_file(path).load()


@pytest.mark.parametrize("read", [_parse, _load, parse_file])
def test_manifest_keeps_what_dbt_wrote(target: Path, read) -> None:
    manifest = read(target / "manifest.json")
    assert manifest.metadata.dbt_version.startswith("2.0.")
    sql, python, javascript = manifest.macros[MACRO].supported_languages
    assert (sql.value, python.value, javascript) == ("sql", "python", "javascript")
    assert manifest.unit_tests[UNIT_TEST].checksum == {"name": "none", "checksum": ""}


def test_run_results_parse(target: Path) -> None:
    results = _parse(target / "run_results.json")
    assert len(results.results) == 10
    assert _load(target / "run_results.json") == results
