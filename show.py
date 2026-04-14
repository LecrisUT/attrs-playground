from __future__ import annotations

from io import StringIO
from typing import Protocol, Self, Any, TypeVar, TYPE_CHECKING

import attr
import attrs
import cattrs
from cattrs import override
from cattrs.gen import (
    make_dict_structure_fn,
    make_dict_unstructure_fn,
    AttributeOverride,
)
from ruamel.yaml import YAML
from typing_protocol_intersection import ProtocolIntersection as Intersection

from utils import set_attr_if_not_defined

if TYPE_CHECKING:
    from container import TmtAttrsMetadata


T = TypeVar("T", bound=attrs.AttrsInstance)
TWithProtocol = TypeVar("TWithProtocol", bound="ShowProtocol")

class ShowProtocol(Protocol):
    def show(self, indent: int = 0) -> str: ...

class ShowField:
    def show(self, meth):
        """
        Decorator for injecting a ``show`` method of the field.
        """
        tmt_metadata: TmtAttrsMetadata = self.metadata["tmt"]
        if tmt_metadata.show:
            raise ValueError("show decorator provided multiple times.")
        tmt_metadata.show = meth
        return meth

def default_field_show(self: TWithProtocol, attribute, value: Any, indent: int = 0):
    if (show_func := getattr(value, "show", None)):
        return show_func(indent=indent)
    print(f"{' '*indent}{attribute.name}: {value}")

def show(self: TWithProtocol, indent: int = 0):
    print(f"{' '*indent}{self.__class__.__name__}")
    indent += 2
    for f in attrs.fields(self):
        show_func = default_field_show
        if (tmt_metadata := f.metadata.get("tmt")):
            tmt_metadata: TmtAttrsMetadata
            if tmt_metadata.show:
                show_func = tmt_metadata.show
        show_func(self, f, getattr(self, f.name), indent=indent)


def inject_show(original_class: type[T]) -> type[Intersection[T, ShowProtocol]]:
    set_attr_if_not_defined(original_class, "show", show)
    return original_class  # type: ignore[return-value]
