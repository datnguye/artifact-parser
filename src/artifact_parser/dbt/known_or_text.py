"""Keep enum values the schema doesn't know yet as plain text."""

from typing import Annotated
from typing import Any
from typing import TypeVar

from pydantic import GetCoreSchemaHandler
from pydantic_core import CoreSchema
from pydantic_core import core_schema


class KeepUnknownText:
    """Annotation that tries the enum first, then accepts any string."""

    def __get_pydantic_core_schema__(
        self, source: Any, handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        choices = [handler(source), core_schema.str_schema()]
        return core_schema.union_schema(choices, mode="left_to_right")


T = TypeVar("T")
KnownOrText = Annotated[T, KeepUnknownText()]
