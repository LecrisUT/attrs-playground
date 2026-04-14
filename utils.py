from __future__ import annotations

from typing import Callable, Any, TypeVar

import attrs

T = TypeVar("T", bound=attrs.AttrsInstance)


def set_attr_if_not_defined(
    cls: type[T],
    name: str,
    default: Callable[..., Any],
    class_method: bool = False,
) -> None:
    """
    See logic around ``attr._make._determine_whether_to_implement``
    """
    if name in cls.__dict__:
        # The class already defines its own method
        return
    if class_method:
        setattr(cls, name, classmethod(default))
    else:
        setattr(cls, name, default)
