"""Low-memory access to a dbt artifact file."""

import json
from pathlib import Path
from typing import Any
from typing import get_args
from typing import get_origin

from pydantic import TypeAdapter

from artifact_parser._native import index_object
from artifact_parser.core.base import BaseArtifactModel
from artifact_parser.dbt.lazy_section import LazySection
from artifact_parser.dbt.utils import get_dbt_schema_version
from artifact_parser.dbt.utils import get_model_class


class LazyArtifact:
    """A dbt artifact whose fields are parsed when you read them.

    It has the same fields as the matching model (e.g. ``ManifestV12``), except
    that JSON objects such as ``nodes`` come back as a :class:`LazySection`.
    """

    def __init__(self, data: bytes) -> None:
        self._data = data
        self._spans = index_object(data, 0, len(data))
        head = {}
        if "metadata" in self._spans:
            start, end = self._spans["metadata"]
            head["metadata"] = json.loads(data[start:end])
        self._model_class = get_model_class(get_dbt_schema_version(head))

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_") or name not in self._model_class.model_fields:
            raise AttributeError(f"This artifact has no field {name!r}.")
        field = self._model_class.model_fields[name]
        span = self._spans.get(field.alias or name)
        if span is None:
            if field.is_required():
                raise AttributeError(f"Required field {name!r} is not in the file.")
            return field.get_default(call_default_factory=True)
        start, end = span
        value_type = _value_type(field.annotation)
        if value_type is not None and self._data[start : start + 1] == b"{":
            section = LazySection(self._data, span, TypeAdapter(value_type))
            setattr(self, name, section)
            return section
        return TypeAdapter(field.annotation).validate_json(self._data[start:end])

    def load(self) -> BaseArtifactModel:
        """Parse the whole file into its regular model, e.g. ``ManifestV12``."""
        return self._model_class.model_validate_json(self._data)


def parse_file(path: str | Path) -> LazyArtifact:
    """Open a dbt artifact file without loading it all as Python objects.

    Raises:
        UnknownArtifactError: if the schema version is missing or unknown.
        ValueError: if the file is not a JSON object.
    """
    return LazyArtifact(Path(path).read_bytes())


def _value_type(annotation: Any) -> Any:
    """Return ``V`` for ``dict[str, V]`` or ``dict[str, V] | None``, else ``None``."""
    for candidate in (annotation, *get_args(annotation)):
        if get_origin(candidate) is dict:
            return get_args(candidate)[1]
    return None
