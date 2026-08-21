"""Demo discovery.

Adding a demo to this site means creating a package under
``playground/demos/`` that exposes ``DEMO`` (or ``DEMOS`` for a module that
contributes several). There is no list of demos to edit, no route to register
and no import to add - which is precisely how this repository stays tidy at
demo number ten.

Packages whose name starts with ``_`` are skipped, so ``demos/_template/`` can
sit there as a copy-me scaffold without ever appearing on the site.
"""

from __future__ import annotations

import importlib
import pkgutil
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Iterator

from playground.core.demo import Demo


@dataclass(frozen=True)
class DemoRegistry:
    """An immutable, slug-indexed view of every discovered demo."""

    demos: tuple[Demo, ...]

    def all(self) -> tuple[Demo, ...]:
        return self.demos

    def ready(self) -> tuple[Demo, ...]:
        return tuple(d for d in self.demos if d.status == "ready")

    def planned(self) -> tuple[Demo, ...]:
        return tuple(d for d in self.demos if d.status == "planned")

    def get(self, slug: str) -> Demo | None:
        return next((d for d in self.demos if d.slug == slug), None)

    def __iter__(self) -> Iterator[Demo]:
        return iter(self.demos)

    def __len__(self) -> int:
        return len(self.demos)


def _iter_demo_modules() -> Iterable[str]:
    import playground.demos as demos_package

    for info in pkgutil.iter_modules(demos_package.__path__):
        if info.name.startswith("_"):
            continue
        yield f"{demos_package.__name__}.{info.name}"


def _collect(module_name: str) -> list[Demo]:
    module = importlib.import_module(module_name)
    found: list[Demo] = []
    single = getattr(module, "DEMO", None)
    if isinstance(single, Demo):
        found.append(single)
    for candidate in getattr(module, "DEMOS", ()):
        if isinstance(candidate, Demo):
            found.append(candidate)
    if not found:
        raise RuntimeError(
            f"{module_name} defines neither DEMO nor DEMOS; either export a Demo "
            f"instance or rename the package with a leading underscore."
        )
    return found


def discover() -> DemoRegistry:
    """Import every demo package and collect what it exports."""
    demos: list[Demo] = []
    for module_name in _iter_demo_modules():
        demos.extend(_collect(module_name))

    seen: dict[str, str] = {}
    for demo in demos:
        if not demo.slug:
            raise RuntimeError(f"{type(demo).__name__} has an empty slug.")
        if demo.slug in seen:
            raise RuntimeError(
                f"Duplicate demo slug {demo.slug!r} "
                f"({seen[demo.slug]} and {type(demo).__name__})."
            )
        seen[demo.slug] = type(demo).__name__

    demos.sort(key=lambda d: (d.order, d.title))
    return DemoRegistry(tuple(demos))


@lru_cache(maxsize=1)
def registry() -> DemoRegistry:
    """The process-wide registry. Rebuilt on reload, which is all dev needs."""
    return discover()
