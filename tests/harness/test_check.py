"""Tests for the layering, vocabulary and proposal-name checks."""

from pathlib import Path

import check
import pytest

ROOT = Path(__file__).parent.parent.parent


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A tiny repo with an ontology that retires one term."""
    ontology = tmp_path / "docs" / "agentic" / "ontology.md"
    ontology.parent.mkdir(parents=True)
    ontology.write_text("# o\n\n## Retired terms\n\n| `OldName` | `NewName` |\n")
    return tmp_path


def _write(repo: Path, path: str, text: str) -> None:
    file = repo / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text)


def test_this_repo_is_clean() -> None:
    assert check.problems(ROOT) == []


@pytest.mark.parametrize(
    ("path", "source"),
    [
        ("core/x.py", "from artifact_parser.dbt import plugin"),
        ("core/x.py", "from artifact_parser import dbt"),
        ("dbt/x.py", "import artifact_parser.dbt_info_schema.loader"),
        ("core/x.py", "from artifact_parser._native import index_object"),
        ("dbt/x.py", "from codegen.dbt import paths"),
        ("__init__.py", "import codegen"),
    ],
)
def test_layering(repo: Path, path: str, source: str) -> None:
    _write(repo, f"src/artifact_parser/{path}", source)
    assert "must not import" in check.problems(repo)[0]


def test_allowed_imports(repo: Path) -> None:
    _write(repo, "src/artifact_parser/dbt/x.py", "import artifact_parser.core.base")
    _write(repo, "src/artifact_parser/dbt/y.py", "import artifact_parser._native")
    _write(repo, "src/artifact_parser/__init__.py", "import artifact_parser.dbt")
    assert check.problems(repo) == []


def test_retired_term(repo: Path) -> None:
    _write(repo, "src/artifact_parser/core/x.py", "OldName = 1")
    assert "retired term OldName" in check.problems(repo)[0]


def test_proposal_name(repo: Path) -> None:
    _write(repo, "docs/agentic/proposals/my-idea.md", "")
    _write(repo, "docs/agentic/proposals/20261205-ab12-my-idea.md", "")
    assert len(check.problems(repo)) == 1
