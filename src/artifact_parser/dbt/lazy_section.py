"""A read-only mapping over one JSON object, parsed one value at a time."""

from collections.abc import Iterator
from collections.abc import Mapping
from typing import Any

from pydantic import TypeAdapter

from artifact_parser._native import index_object


class LazySection(Mapping[str, Any]):
    """Maps each key to its typed value, parsing it on every access.

    Values are not cached, so looping over a huge section stays cheap on memory.
    Keep your own reference to a value you need more than once.
    """

    def __init__(self, data: bytes, span: tuple[int, int], adapter: TypeAdapter):
        self._data = data
        self._spans = index_object(data, *span)
        self._adapter = adapter

    def __getitem__(self, key: str) -> Any:
        start, end = self._spans[key]
        return self._adapter.validate_json(self._data[start:end])

    def __contains__(self, key: object) -> bool:
        return key in self._spans

    def __iter__(self) -> Iterator[str]:
        return iter(self._spans)

    def __len__(self) -> int:
        return len(self._spans)
