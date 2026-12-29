from __future__ import annotations

from . import operators, properties, ui

_MODULES = (
    properties,
    operators,
    ui,
)


def register() -> None:
    for mod in _MODULES:
        mod.register()


def unregister() -> None:
    for mod in reversed(_MODULES):
        mod.unregister()
