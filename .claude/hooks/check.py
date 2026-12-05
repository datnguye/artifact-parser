"""Check layering, retired words and proposal names."""

import ast
import re
import sys
from pathlib import Path

from changed_files import ROOT

PACKAGE = "artifact_parser"
NATIVE_USER = "dbt"
PROPOSAL_NAME = re.compile(r"(0000-template|\d{8}-[0-9a-f]{4}-[a-z0-9-]+)\.md")


def _imports(source: str) -> list[str]:
    names = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names += [f"{node.module}.{alias.name}" for alias in node.names]
    return names


def _layering(root: Path) -> list[str]:
    """Plugins see only ``core`` (``dbt`` also the native module), never each other."""
    package = root / "src" / PACKAGE
    problems = []
    for file in sorted(package.rglob("*.py")):
        area = file.relative_to(package).parts[0]
        for name in _imports(file.read_text()):
            top, _, rest = name.partition(".")
            target = rest.partition(".")[0]
            allowed = {"", "core", area} | (
                {"_native"} if area == NATIVE_USER else set()
            )
            crosses = top == PACKAGE and target not in allowed
            if top == "codegen" or (crosses and area != "__init__.py"):
                problems.append(f"{file.relative_to(root)} must not import {name}")
    return problems


def _retired_terms(root: Path) -> list[str]:
    ontology = (root / "docs" / "agentic" / "ontology.md").read_text()
    _, _, retired = ontology.partition("## Retired terms")
    terms = re.findall(r"^\| `([^`]+)` \|", retired, re.M)
    return [
        f"{file.relative_to(root)} uses the retired term {term}"
        for file in sorted((root / "src").rglob("*.py"))
        for term in terms
        if re.search(rf"\b{re.escape(term)}\b", file.read_text())
    ]


def _proposal_names(root: Path) -> list[str]:
    proposals = root / "docs" / "agentic" / "proposals"
    return [
        f"{file.relative_to(root)} is not named <YYYYMMDD>-<4 hex>-<slug>.md"
        for file in sorted(proposals.glob("*.md"))
        if not PROPOSAL_NAME.fullmatch(file.name)
    ]


def problems(root: Path) -> list[str]:
    """Return every problem found under ``root``."""
    return _layering(root) + _retired_terms(root) + _proposal_names(root)


if __name__ == "__main__":
    found = problems(ROOT)
    for problem in found:
        print(f"check: {problem}", file=sys.stderr)
    sys.exit(1 if found else 0)
