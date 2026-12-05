"""Read the JSON payload Claude Code sends a hook on stdin."""

import json
import sys


def hook_input() -> dict:
    """Return the payload, or an empty dict when there is none."""
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}
