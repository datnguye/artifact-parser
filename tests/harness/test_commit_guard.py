"""Tests for the conventional-commit guard."""

import commit_guard
import pytest


@pytest.mark.parametrize(
    "message",
    ["feat: add parse_file", "fix(dbt)!: drop v1", "deps: bump x", "Merge branch 'a'"],
)
def test_accepts(message: str) -> None:
    assert commit_guard.commit_problem(message) is None


@pytest.mark.parametrize(
    "message", ["Add stuff", "feat: Upper case", "wip: x", "feat: " + "x" * 80, ""]
)
def test_rejects(message: str) -> None:
    assert "conventional commit" in commit_guard.commit_problem(message)


def test_skips_comment_lines() -> None:
    assert commit_guard.commit_problem("# hint\n\nfix: it\n\nbody") is None


@pytest.mark.parametrize(
    ("command", "message"),
    [
        ("git commit -m 'feat: a'", "feat: a"),
        ('git add . && git commit -am "fix: b"', "fix: b"),
        ("git commit -F - <<'EOF'\nfeat: c\n\nbody\nEOF", "feat: c\n\nbody"),
        ("git commit -m \"$(cat <<'EOF'\nfeat: d\nEOF\n)\"", "feat: d"),
        ("git commit --amend --no-edit", None),
        ("git commit --amend --no-edit\ncat <<'EOF'\nUnrelated text\nEOF", None),
        ("git log", None),
        ("git -C /repo commit -m 'fix: e'", "fix: e"),
        ("cd /repo && GIT_EDITOR=true git commit -m 'fix: f'", "fix: f"),
        ("echo 'run git commit -m \"Not a commit\"'", None),
        ('python3 -c \'x = "git " + "commit -m "; y = " Text"\'', None),
    ],
)
def test_message_from_command(command: str, message: str | None) -> None:
    assert commit_guard.message_from(command) == message
