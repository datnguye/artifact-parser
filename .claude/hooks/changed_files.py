"""List the files the current change touches."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def _git(*args: str) -> list[str]:
    command = ["git", "-C", str(ROOT), *args]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    return result.stdout.splitlines()


def changed_files(base: str | None = None) -> list[str]:
    """Return files changed since ``base``, or uncommitted ones without a base."""
    if base:
        return _git("diff", "--name-only", f"{base}...HEAD")
    untracked = _git("ls-files", "--others", "--exclude-standard")
    return sorted({*_git("diff", "--name-only", "HEAD"), *untracked})
