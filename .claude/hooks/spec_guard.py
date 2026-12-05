"""Spec first, test first: code may only change along with its contract and tests.

``spec_guard.py [--base REF]`` checks a change; ``--hook`` is the Claude Code Stop hook.
"""

import argparse
import json
import re
import subprocess
import sys

from changed_files import ROOT
from changed_files import changed_files
from hook_input import hook_input
from slice_guard import accepted_paths
from slice_guard import covers

# Regenerated files follow the generator's own spec, so they need no new one.
BEHAVIOUR = re.compile(
    r"rust/|src/(?!.*/(generated|resources)/)(?!codegen/dbt/versions\.py$)"
)
CONTRACT = re.compile(r"docs/agentic/((spec|ontology)\.md$|(decisions|proposals)/)")
PROPOSALS = ROOT / "docs" / "agentic" / "proposals"


def spec_problems(files: list[str], accepted: list[str] | None = None) -> list[str]:
    """Return what is missing next to the changed code."""
    code = [file for file in files if BEHAVIOUR.match(file)]
    if not code:
        return []
    problems = []
    owned = all(any(covers(path, f) for path in accepted or []) for f in code)
    if not owned and not any(CONTRACT.match(file) for file in files):
        problems.append(
            f"{', '.join(code[:3])} changed but the contract in docs/agentic/ did not. "
            "Spec first: update it, or say why behaviour did not change."
        )
    if not any(file.startswith("tests/") for file in files):
        problems.append("Code changed but no test did.")
    return problems


def stop_hook() -> int:
    """Ask Claude Code to continue when the contract or tests are missing."""
    if hook_input().get("stop_hook_active"):
        return 0
    try:
        problems = spec_problems(changed_files(), accepted_paths(PROPOSALS))
    except subprocess.CalledProcessError:
        return 0
    if problems:
        reason = "Spec-driven check before stopping:\n- " + "\n- ".join(problems)
        reason += "\nFix it, or reply with one line on why this change needs neither."
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--hook", action="store_true")
    args = parser.parse_args()
    if args.hook:
        return stop_hook()
    problems = spec_problems(changed_files(args.base), accepted_paths(PROPOSALS))
    for problem in problems:
        print(f"spec-guard: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
