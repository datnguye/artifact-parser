"""Tests for the spec-first, test-first guard."""

import pytest
import spec_guard

CODE = "src/artifact_parser/dbt/plugin.py"
TEST = "tests/artifact_parser/dbt/test_plugin.py"
PROPOSAL = "docs/agentic/proposals/20261205-ab12-x.md"


@pytest.mark.parametrize("code", [CODE, "rust/src/lib.rs"])
def test_code_needs_contract_and_tests(code: str) -> None:
    problems = spec_guard.spec_problems([code])
    assert len(problems) == 2
    assert "Spec first" in problems[0]
    assert "no test" in problems[1]


@pytest.mark.parametrize(
    "contract",
    ["docs/agentic/spec.md", "docs/agentic/decisions/0009-x.md", PROPOSAL],
)
def test_code_with_contract_and_tests_passes(contract: str) -> None:
    assert spec_guard.spec_problems([CODE, TEST, contract]) == []


def test_accepted_slice_counts_as_contract() -> None:
    assert spec_guard.spec_problems([CODE, TEST], ["src/artifact_parser/dbt/"]) == []


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "uv.lock",
        "src/artifact_parser/dbt/generated/parser.py",
        "src/artifact_parser/dbt/resources/manifest/manifest_v13.json",
        "src/codegen/dbt/versions.py",
    ],
)
def test_regenerated_files_and_docs_need_nothing(path: str) -> None:
    assert spec_guard.spec_problems([path]) == []
