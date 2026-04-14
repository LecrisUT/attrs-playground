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
TWithProtocol = TypeVar("TWithProtocol", bound="SerializeProtocol")

class SerializeProtocol(Protocol):
    @classmethod
    def from_yaml(cls, data: str) -> Self: ...
    def to_yaml(self) -> str: ...
    @classmethod
    def from_raw(cls, data: Any) -> Self: ...
    def to_raw(self) -> Any: ...

_converter = cattrs.Converter()

def from_yaml(cls: type[TWithProtocol], data: str) -> TWithProtocol:
    yaml = YAML(typ="safe")
    raw_data = yaml.load(data)
    return cls.from_raw(raw_data)


def to_yaml(self: TWithProtocol) -> str:
    """
    Docstring test
    """
    stringio = StringIO()
    yaml = YAML(typ="safe")
    yaml.dump(self.to_raw(), stringio)
    return stringio.getvalue()


def from_raw(cls: type[TWithProtocol], data: str) -> TWithProtocol:
    return _converter.structure(data, cls)


def to_raw(self: TWithProtocol) -> Any:
    return _converter.unstructure(self)

class SerializationField:
    def from_raw(self, meth):
        """
        Decorator for injecting a ``from_raw`` method of the field.
        """
        # TODO: Align with `@x.converter` design
        tmt_metadata: TmtAttrsMetadata = self.metadata["tmt"]
        if tmt_metadata.from_raw:
            raise ValueError("show decorator provided multiple times.")
        tmt_metadata.from_raw = lambda obj, value: meth(obj, self, value)
        return meth

    def to_raw(self, meth):
        """
        Decorator for injecting a ``to_raw`` method of the field.
        """
        # TODO: Align with `@x.converter` design
        tmt_metadata: TmtAttrsMetadata = self.metadata["tmt"]
        if tmt_metadata.to_raw:
            raise ValueError("show decorator provided multiple times.")
        tmt_metadata.to_raw = lambda obj: meth(obj, self)
        return meth

def inject_serialization(original_class: type[T]) -> type[Intersection[T, SerializeProtocol]]:
    from container import TmtAttrsMetadata

    set_attr_if_not_defined(original_class, "from_yaml", from_yaml, class_method=True)
    set_attr_if_not_defined(original_class, "to_yaml", to_yaml)
    set_attr_if_not_defined(original_class, "from_raw", from_raw, class_method=True)
    set_attr_if_not_defined(original_class, "to_raw", to_raw)
    attr_overrides: dict[str, AttributeOverride] = {}
    for f in attrs.fields(original_class):
        f: attr.Attribute
        tmt_metadata = f.metadata.get("tmt", TmtAttrsMetadata())
        attr_overrides[f.name] = override(
            rename=tmt_metadata.rename(f.name),
            struct_hook=tmt_metadata.from_raw,
            unstruct_hook=tmt_metadata.to_raw,
            omit_if_default=True,
        )
    _converter.register_structure_hook(
        original_class,
        make_dict_structure_fn(
            original_class,
            _converter,
            **attr_overrides,
        ),
    )
    _converter.register_unstructure_hook(
        original_class,
        make_dict_unstructure_fn(
            original_class,
            _converter,
            **attr_overrides,
        ),
    )
    return original_class  # type: ignore[return-value]
