"""Only let one-line conventional commits through.

``commit_guard.py <message file>`` is the git commit-msg hook; ``--hook`` reads a
Claude Code Bash call from stdin instead.
"""

import re
import sys
from pathlib import Path

from hook_input import hook_input

TYPES = [
    "feat",
    "fix",
    "docs",
    "test",
    "refactor",
    "perf",
    "chore",
    "ci",
    "build",
    "deps",
    "revert",
]
PATTERN = re.compile(rf"({'|'.join(TYPES)})(\([a-z0-9-]+\))?!?: [^A-Z\s].*")
MAX_SUBJECT = 72
COMMIT = re.compile(
    r"(?:^|[\n;|&(])\s*(?:\w+=\S*\s+)*git(?:\s+-[cC]\s+\S+)*\s+commit\b"
)
HEREDOC = re.compile(r"[^\n|;&]*<<\s*['\"]?(\w+)['\"]?\n(.*?)\n\1", re.S)
QUOTED = re.compile(
    r"[^\n|;&]*?(?:\s-[a-zA-Z]*m\s*|\s--message[=\s]+)(['\"])(.*?)\1", re.S
)


def commit_problem(message: str) -> str | None:
    """Return what is wrong with a commit message, or ``None``."""
    lines = (line for line in message.splitlines() if line.strip())
    subject = next((line for line in lines if not line.startswith("#")), "")
    if re.match(r"(Merge|Revert) ", subject):
        return None
    if PATTERN.fullmatch(subject) and len(subject) <= MAX_SUBJECT:
        return None
    return (
        f'"{subject}" is not a conventional commit: <type>(<scope>)?: <lower-case '
        f"summary>, at most {MAX_SUBJECT} characters, type one of {', '.join(TYPES)}"
    )


def message_from(command: str) -> str | None:
    """Return the message a ``git commit`` command passes inline, if any."""
    commit = COMMIT.search(command)
    if not commit:
        return None
    rest = command[commit.end() :]
    if heredoc := HEREDOC.match(rest):
        return heredoc[2]
    quoted = QUOTED.match(rest)
    return quoted[2] if quoted else None


def main() -> int:
    """Run as a Claude Code hook (exit 2 blocks) or a git hook (exit 1 blocks)."""
    hook = "--hook" in sys.argv
    if hook:
        message = message_from(hook_input().get("tool_input", {}).get("command", ""))
    else:
        message = Path(sys.argv[1]).read_text()
    problem = None if message is None else commit_problem(message)
    if problem:
        print(f"commit-guard: {problem}", file=sys.stderr)
        return 2 if hook else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
