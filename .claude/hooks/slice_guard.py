"""Check that a proposal's work breakdown gives every file exactly one owner.

``slice_guard.py <proposal> [--slice NAME --base REF]``; with ``--slice``, also check
that the current change stays inside that slice.
"""

import argparse
import re
import sys
from itertools import combinations
from pathlib import Path

from changed_files import changed_files

CONTRACT = "docs/agentic/"
NONE = {"", "-", "—"}


def covers(owned: str, file: str) -> bool:
    """Return whether ``owned`` (a file, or a folder ending in ``/``) holds ``file``."""
    return file.startswith(owned) if owned.endswith("/") else file == owned


def mirror_of(source: str) -> str:
    """Return the test path for a ``src/`` file or folder."""
    mirrored = re.sub(r"^src/", "tests/", source)
    return re.sub(r"([^/]+\.py)$", r"test_\1", mirrored)


def slices_of(markdown: str) -> list[dict]:
    """Parse the ``## Work breakdown`` table into slices."""
    _, _, section = markdown.partition("## Work breakdown")
    rows = re.findall(r"^\|(?!\s*-)(.*)\|$", section.split("\n## ")[0], re.M)[1:]
    slices = []
    for row in rows:
        name, _owner, paths, after = (cell.strip() for cell in row.split("|"))
        waits = [item.strip() for item in after.split(",")]
        slices.append(
            {
                "name": name,
                "paths": re.findall(r"`([^`]+)`", paths),
                "after": [item for item in waits if item not in NONE],
            }
        )
    return slices


def breakdown_problems(slices: list[dict]) -> list[str]:
    """Return every reason the slices could conflict."""
    if not slices:
        return ['no "## Work breakdown" table']
    names = {item["name"] for item in slices}
    problems = []
    for item in slices:
        name, paths = item["name"], item["paths"]
        for path in paths:
            if path.startswith(CONTRACT):
                problems.append(f"{name}: {path} is contract, frozen once accepted")
            needs_test = path.startswith("src/") and not path.endswith("__init__.py")
            test = mirror_of(path)
            if needs_test and not any(covers(owned, test) for owned in paths):
                problems.append(f"{name}: {path} without its test {test}")
        for waits in item["after"]:
            if waits not in names:
                problems.append(f"{name}: depends on unknown slice {waits}")
    for one, two in combinations(slices, 2):
        for a in one["paths"]:
            for b in two["paths"]:
                if covers(a, b) or covers(b, a):
                    owners = f"{one['name']} and {two['name']}"
                    problems.append(f"{owners} both own {a if covers(a, b) else b}")
    return problems


def stray_files(item: dict, files: list[str]) -> list[str]:
    """Return the changed files a slice does not own."""
    return [f for f in files if not any(covers(owned, f) for owned in item["paths"])]


def accepted_paths(proposals: Path) -> list[str]:
    """Return every path owned by a slice of an accepted proposal."""
    texts = [file.read_text() for file in sorted(proposals.glob("*.md"))]
    accepted = [
        text for text in texts if re.search(r"^- Status: Accepted$", text, re.M)
    ]
    return [p for text in accepted for item in slices_of(text) for p in item["paths"]]


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser()
    parser.add_argument("proposal", type=Path)
    parser.add_argument("--slice")
    parser.add_argument("--base")
    args = parser.parse_args()
    slices = slices_of(args.proposal.read_text())
    problems = breakdown_problems(slices)
    if args.slice:
        item = next((item for item in slices if item["name"] == args.slice), None)
        if item is None:
            problems.append(f"no slice named {args.slice}")
        else:
            stray = stray_files(item, changed_files(args.base))
            problems += [f"{file} is outside slice {args.slice}" for file in stray]
    for problem in problems:
        print(f"slice-guard: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
