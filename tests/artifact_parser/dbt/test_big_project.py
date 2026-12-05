"""A large open-source dbt project (Tuva), as dbt 2.0 wrote its manifest.

``test_lazy_artifact.py`` also compares ``parse_file`` with ``parse`` on it.
"""

import json
import tracemalloc
from collections import Counter
from pathlib import Path

from artifact_parser import parse
from artifact_parser.dbt import parse_file


def test_parses_completely(tuva_manifest: Path) -> None:
    raw = json.loads(tuva_manifest.read_text())
    manifest = parse(raw)
    assert len(manifest.nodes) == 1268
    assert len(manifest.unit_tests) == 134
    assert Counter(node.resource_type for node in manifest.nodes.values()) == Counter(
        node["resource_type"] for node in raw["nodes"].values()
    )


def test_looping_over_nodes_stays_under_twice_the_file_size(
    tuva_manifest: Path,
) -> None:
    for _ in parse_file(tuva_manifest).nodes.values():
        pass
    tracemalloc.start()
    count = sum(1 for _ in parse_file(tuva_manifest).nodes.values())
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert count == 1268
    assert peak < 2 * tuva_manifest.stat().st_size
