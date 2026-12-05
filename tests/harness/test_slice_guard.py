"""Tests for the work-breakdown guard."""

from pathlib import Path

import slice_guard

PROPOSAL = """# x

- Status: {status}

## Work breakdown

| Slice | Owner | Paths | After |
|---|---|---|---|
| core | | `src/a/x.py`, `tests/a/test_x.py` | — |
| docs | | `README.md` | core |

## Out of scope
"""


def _slice(name: str, *paths: str, after: tuple[str, ...] = ()) -> dict:
    return {"name": name, "paths": list(paths), "after": list(after)}


def test_reads_slices() -> None:
    assert slice_guard.slices_of(PROPOSAL) == [
        _slice("core", "src/a/x.py", "tests/a/test_x.py"),
        _slice("docs", "README.md", after=("core",)),
    ]


def test_good_breakdown_has_no_problems() -> None:
    assert slice_guard.breakdown_problems(slice_guard.slices_of(PROPOSAL)) == []


def test_missing_table() -> None:
    assert slice_guard.breakdown_problems(slice_guard.slices_of("# x")) == [
        'no "## Work breakdown" table'
    ]


def test_reports_each_problem() -> None:
    problems = slice_guard.breakdown_problems(
        [
            _slice("a", "src/a/", "tests/a/", "docs/agentic/spec.md"),
            _slice("b", "src/a/x.py", after=("ghost",)),
        ]
    )
    text = "\n".join(problems)
    assert "a: docs/agentic/spec.md is contract" in text
    assert "a and b both own src/a/" in text
    assert "b: src/a/x.py without its test tests/a/test_x.py" in text
    assert "b: depends on unknown slice ghost" in text


def test_stray_files() -> None:
    owned = _slice("a", "src/a/")
    assert slice_guard.stray_files(owned, ["src/a/x.py", "README.md"]) == ["README.md"]


def test_only_accepted_proposals_grant_paths(tmp_path: Path) -> None:
    (tmp_path / "draft.md").write_text(PROPOSAL.format(status="Draft"))
    assert slice_guard.accepted_paths(tmp_path) == []
    (tmp_path / "yes.md").write_text(PROPOSAL.format(status="Accepted"))
    assert "src/a/x.py" in slice_guard.accepted_paths(tmp_path)
