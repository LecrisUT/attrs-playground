from __future__ import annotations

from typing import (
    dataclass_transform,
    TypeVar,
    ClassVar,
    TYPE_CHECKING,
    overload,
    Callable,
    Any,
)

import attr
import attrs
import cattrs
from typing_protocol_intersection import ProtocolIntersection as Intersection

from serialization import SerializeProtocol, inject_serialization, SerializationField
from show import inject_show, ShowField

T = TypeVar("T")


@attrs.define
class TmtAttrsMetadata:
    show: Callable[..., str] | None = None
    from_raw: Callable[..., Any] | None = None
    to_raw: Callable[..., Any] | None = None
    rename: Callable[[str], str] = lambda x: x.replace("_", "-")
    show: Callable[..., None] | None = None


class TmtCountingAttr(
    attr._make._CountingAttr,
    SerializationField,
    ShowField,
):
    def __init__(self, ca):
        for f in ca.__slots__:
            setattr(self, f, getattr(ca, f))
        attr._make._CountingAttr.cls_counter -= 1
        self.counter -= 1


@overload
def field(
    *,
    default: None = None,
    **kwargs: Any,
) -> Any: ...


@overload
def field(
    *,
    default: T,
    **kwargs: Any,
) -> T: ...


def field(*, metadata=None, **kwargs: Any) -> Any:
    """
    See ``attr._make.attrib`` and ``attr._make._CountingAttr``
    """
    if not metadata:
        metadata = {}
    metadata.setdefault("tmt", TmtAttrsMetadata())
    return TmtCountingAttr(attrs.field(**kwargs, metadata=metadata))


@overload
@dataclass_transform(field_specifiers=(field,), kw_only_default=True)
def container(
    maybe_cls: type[T],
) -> Callable[[type[T]], type[Intersection[T, SerializeProtocol]]]: ...


@overload
@dataclass_transform(field_specifiers=(field,), kw_only_default=True)
def container(
    maybe_cls: None = None,
) -> Callable[[type[T]], type[Intersection[T, SerializeProtocol]]]: ...


def container(maybe_cls=None):
    def wrap(cls: type[T]) -> type[T]:
        assert cls is not None
        cls = attrs.define(cls)
        cls = inject_serialization(cls)
        cls = inject_show(cls)
        return cls

    if maybe_cls is None:
        return wrap
    return wrap(maybe_cls)


@dataclass_transform(field_specifiers=(field,), kw_only_default=True)
class MyMeta(type):
    _converter: ClassVar[cattrs.Converter] = cattrs.Converter()

    def __new__(cls, name, bases, dct):
        if "__attrs_attrs__" in dct:
            # Special case during the attrs.define execution to avoid infinite
            # recursion. https://github.com/python-attrs/attrs/issues/465
            return super().__new__(cls, name, bases, dct)
        # Main loop where we let attrs make it a dataclass and we do our
        # additions
        return container(super().__new__(cls, name, bases, dct))


__all__ = [
    "container",
    "field",
]
