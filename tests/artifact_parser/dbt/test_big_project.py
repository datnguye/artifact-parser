"""A large open-source dbt project (Tuva), built with dbt 1 and dbt 2.

``test_lazy_artifact.py`` also compares ``parse_file`` with ``parse`` on every file.
"""

import json
import tracemalloc
from collections import Counter
from pathlib import Path

import pytest

from artifact_parser import parse
from artifact_parser.dbt import parse_file
from artifact_parser.dbt_info_schema import parse_info_schema
from tests.conftest import DATA_DIR
from tests.conftest import TUVA_ENGINES

RUN_RESULTS = {
    "dbt_1": Counter(success=663, **{"pass": 587}),
    "dbt_2": Counter(success=662, skipped=36, **{"pass": 587}),
}


def _read(path: Path):
    return parse(json.loads(path.read_text()))


@pytest.fixture(params=TUVA_ENGINES)
def engine(request: pytest.FixtureRequest, tuva_dir: Path) -> Path:
    """The artifacts 1 dbt version wrote."""
    return tuva_dir / request.param


def test_every_artifact_parses_completely(engine: Path) -> None:
    manifest = _read(engine / "manifest.json")
    assert len(manifest.nodes) == 1268
    assert len(manifest.unit_tests) == 134
    assert Counter(node.resource_type for node in manifest.nodes.values()) == Counter(
        model=571, test=569, seed=127, operation=1
    )
    assert len(_read(engine / "catalog.json").nodes) == 662
    results = _read(engine / "run_results.json").results
    statuses = Counter(result.status.value for result in results)
    assert statuses == RUN_RESULTS[engine.name]
    assert _read(engine / "sources.json").results == []


def test_info_schema_parses() -> None:
    info = parse_info_schema(DATA_DIR / "tuva" / "dbt_2" / "info_schema" / "v1")
    assert info.dbt_project[0].dbt_version == "2.0.15"
    assert len(info.dbt_models) == 616
    assert len(info.dbt_unit_tests) == 185
    assert len(info.dbt_rt_run_results) == 1285


def test_looping_over_nodes_stays_under_twice_the_file_size(engine: Path) -> None:
    manifest = engine / "manifest.json"
    for _ in parse_file(manifest).nodes.values():
        pass
    tracemalloc.start()
    count = sum(1 for _ in parse_file(manifest).nodes.values())
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert count == 1268
    assert peak < 2 * manifest.stat().st_size
