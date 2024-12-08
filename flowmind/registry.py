"""Step registry.

A "step" is the unit of work in a flow. Steps are Python classes
registered by name; YAML refers to them by that name.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable, Type


class Step(ABC):
    """Base class for steps.

    A step takes a State, does something, and either updates State
    in-place or returns a dict of outputs to merge.
    """

    name: str = "base"

    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs

    @abstractmethod
    def run(self, state: "State") -> dict[str, Any] | None: ...


_REGISTRY: dict[str, Type[Step]] = {}


def register(name: str) -> Callable[[Type[Step]], Type[Step]]:
    def deco(cls: Type[Step]) -> Type[Step]:
        if name in _REGISTRY:
            raise ValueError(f"step '{name}' already registered")
        cls.name = name
        _REGISTRY[name] = cls
        return cls
    return deco


def build(name: str, **kw: Any) -> Step:
    if name not in _REGISTRY:
        raise KeyError(
            f"unknown step '{name}'. registered: {sorted(_REGISTRY)}")
    return _REGISTRY[name](**kw)


def list_steps() -> list[str]:
    return sorted(_REGISTRY)


# avoid circular import
from .state import State  # noqa: E402
