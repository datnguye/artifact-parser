"""Shared fixtures for the test suite (DRY — no per-test artifact literals)."""

import lzma
from pathlib import Path

import pytest

CATALOG_V1_URL = "https://schemas.getdbt.com/dbt/catalog/v1.json"
MANIFEST_V12_URL = "https://schemas.getdbt.com/dbt/manifest/v12.json"
SOURCES_V3_URL = "https://schemas.getdbt.com/dbt/sources/v3.json"
RUN_RESULTS_V6_URL = "https://schemas.getdbt.com/dbt/run-results/v6.json"


def _artifact(schema_url: str, **extra: object) -> dict:
    """Build a minimal dbt artifact dict with the given schema version."""
    return {"metadata": {"dbt_schema_version": schema_url}, **extra}


@pytest.fixture
def catalog_v1() -> dict:
    """A minimal but valid ``catalog.json`` v1 artifact."""
    return _artifact(CATALOG_V1_URL, nodes={}, sources={})


@pytest.fixture
def manifest_v12() -> dict:
    """A minimal but valid ``manifest.json`` v12 artifact."""
    return _artifact(
        MANIFEST_V12_URL,
        nodes={},
        sources={},
        macros={},
        docs={},
        exposures={},
        metrics={},
        groups={},
        selectors={},
        disabled={},
        parent_map={},
        child_map={},
        group_map={},
        saved_queries={},
        semantic_models={},
        unit_tests={},
    )


@pytest.fixture
def sources_v3() -> dict:
    """A minimal but valid ``sources.json`` v3 artifact."""
    return _artifact(SOURCES_V3_URL, results=[], elapsed_time=0.0)


@pytest.fixture
def run_results_v6() -> dict:
    """A minimal but valid ``run-results.json`` v6 artifact."""
    return _artifact(RUN_RESULTS_V6_URL, results=[], elapsed_time=0.0, args={})


DATA_DIR = Path(__file__).parent / "data"


TUVA_ENGINES = ("dbt_1", "dbt_2")
TUVA_FILES = ("manifest", "catalog", "run_results", "sources")


@pytest.fixture(scope="session")
def tuva_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A large open-source project's artifacts, as dbt 1 and dbt 2 wrote them."""
    root = tmp_path_factory.mktemp("tuva")
    for engine in TUVA_ENGINES:
        (root / engine).mkdir()
        for name in TUVA_FILES:
            packed = DATA_DIR / "tuva" / engine / f"{name}.json.xz"
            unpacked = lzma.decompress(packed.read_bytes())
            (root / engine / f"{name}.json").write_bytes(unpacked)
    return root


INFO_SCHEMA_DATA = DATA_DIR
INFO_SCHEMA_SAMPLES = ("info_schema_v1_fusion", "info_schema_v1_oss")


@pytest.fixture(params=INFO_SCHEMA_SAMPLES)
def info_schema_dir(request: pytest.FixtureRequest) -> Path:
    """Each real dbt 2.0 ``info_schema/v1`` sample directory (Fusion, OSS)."""
    return INFO_SCHEMA_DATA / request.param


@pytest.fixture
def fusion_info_schema_dir() -> Path:
    """The Fusion ``--static-analysis strict`` sample (has column lineage)."""
    return INFO_SCHEMA_DATA / INFO_SCHEMA_SAMPLES[0]


@pytest.fixture
def info_schema_tables() -> dict:
    """A minimal valid table dict for the info-schema plugin."""
    return {"dbt.project": [{"schema_version": 1, "project_name": "p"}]}
