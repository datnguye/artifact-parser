"""Match dbt node unions on ``resource_type`` instead of trying every member."""

from enum import Enum
from typing import Annotated
from typing import Any
from typing import Literal
from typing import TypeVar
from typing import Union
from typing import get_args
from typing import get_origin

from pydantic import GetCoreSchemaHandler
from pydantic_core import CoreSchema
from pydantic_core import core_schema

TAG_FIELD = "resource_type"


class ByResourceType:
    """Annotation that only validates the union members a ``resource_type`` allows.

    Every dbt node model requires ``resource_type`` with a fixed set of values, so
    the skipped members could never have matched: the result is the same as the
    plain union's, several times faster. Members sharing a value (dbt has two kinds
    of ``test``) stay a plain union. If a member has no fixed values, e.g. because a
    caller patched the models, the whole union stays plain.
    """

    def __get_pydantic_core_schema__(
        self, source: Any, handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        members: dict[Any, list[type]] = {}
        for model in get_args(source):
            field = getattr(model, "model_fields", {}).get(TAG_FIELD)
            tags = _tags(field.annotation) if field else []
            if not tags:
                return handler(source)
            for tag in tags:
                members.setdefault(tag, []).append(model)
        choices = {
            tag: handler.generate_schema(Union[tuple(models)])  # noqa: UP007
            for tag, models in members.items()
        }
        return core_schema.tagged_union_schema(choices, discriminator=TAG_FIELD)


def _tags(annotation: Any) -> list[Any]:
    """Return every value a ``Literal`` or ``Enum`` accepts; empty for other types."""
    if isinstance(annotation, type) and issubclass(annotation, Enum):
        return [tag for member in annotation for tag in (member, member.value)]
    return list(get_args(annotation)) if get_origin(annotation) is Literal else []


T = TypeVar("T")
ResourceUnion = Annotated[T, ByResourceType()]
