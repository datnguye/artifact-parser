"""Importing the package must not load models or pyarrow nobody asked for."""

import subprocess
import sys

import pytest

import artifact_parser.dbt_info_schema

CHECK = """
import sys, artifact_parser
heavy = [m for m in sys.modules if m == "pyarrow" or ".dbt.generated.models" in m]
sys.exit(", ".join(heavy) or 0)
"""


def test_import_is_light() -> None:
    result = subprocess.run([sys.executable, "-c", CHECK], capture_output=True)
    assert result.returncode == 0, result.stderr.decode()


def test_unknown_info_schema_attribute() -> None:
    with pytest.raises(AttributeError, match="nope"):
        _ = artifact_parser.dbt_info_schema.nope
