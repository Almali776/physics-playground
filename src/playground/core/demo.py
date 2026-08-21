"""What a demo declares about itself.

The web layer builds the entire user interface - every slider, every readout,
every page - from these declarations. A demo author never writes HTML for a
control panel, and the framework never learns the name of a demo.
"""

from __future__ import annotations

import inspect
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Sequence

from playground.core.simulation import Simulation

Status = Literal["ready", "planned"]


@dataclass(frozen=True)
class Control:
    """One knob the student can turn.

    Rendered automatically as a slider, a switch or a dropdown. The ``value``
    the browser sends back is passed straight to
    :meth:`Simulation.apply_controls`, keyed by :attr:`key`.
    """

    key: str
    label: str
    kind: Literal["slider", "toggle", "select"] = "slider"
    default: Any = 0.0
    minimum: float = 0.0
    maximum: float = 1.0
    step: float = 0.01
    unit: str = ""
    help: str = ""
    #: For ``kind="select"``: ``[{"value": "ar", "label": "Argon"}, ...]``
    options: Sequence[dict[str, Any]] = field(default_factory=tuple)
    #: Controls sharing a group name are boxed together in the panel.
    group: str = "Controls"

    def as_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "label": self.label,
            "kind": self.kind,
            "default": self.default,
            "min": self.minimum,
            "max": self.maximum,
            "step": self.step,
            "unit": self.unit,
            "help": self.help,
            "options": list(self.options),
            "group": self.group,
        }


@dataclass(frozen=True)
class Readout:
    """One number the simulation reports back to the student."""

    key: str
    label: str
    unit: str = ""
    #: Decimal places used when formatting the value.
    digits: int = 2
    help: str = ""
    #: ``"measured"`` values come from counting what the particles actually do;
    #: ``"predicted"`` values come from the textbook formula. Showing both, and
    #: labelling which is which, is the entire pedagogical point of this repo.
    origin: Literal["measured", "predicted", "setting"] = "measured"

    def as_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "label": self.label,
            "unit": self.unit,
            "digits": self.digits,
            "help": self.help,
            "origin": self.origin,
        }


class Demo(ABC):
    """Base class for everything that appears on the index page."""

    #: URL fragment: ``/demos/<slug>``. Must be unique.
    slug: str = ""
    title: str = ""
    #: One sentence shown on the index card.
    tagline: str = ""
    #: Topic labels, e.g. ``("thermodynamics", "statistical mechanics")``.
    topics: tuple[str, ...] = ()
    #: Sort order on the index page.
    order: int = 100
    status: Status = "planned"

    @property
    def package_dir(self) -> Path:
        """Directory of the module that defines this demo."""
        return Path(inspect.getfile(type(self))).resolve().parent

    @property
    def content_dir(self) -> Path:
        """Where this demo's ``.md`` files live."""
        return self.package_dir / "content"

    @property
    def static_dir(self) -> Path | None:
        """Per-demo JS/CSS, served from ``/demos/<slug>/static/``."""
        candidate = self.package_dir / "static"
        return candidate if candidate.is_dir() else None

    @property
    def explanation_path(self) -> Path:
        return self.content_dir / "explanation.md"

    @property
    def notes_path(self) -> Path | None:
        candidate = self.content_dir / "notes.md"
        return candidate if candidate.is_file() else None

    @property
    def client_module(self) -> str | None:
        """URL of the ES module that draws this demo, if it has one."""
        return None

    @property
    def controls(self) -> Sequence[Control]:
        return ()

    @property
    def readouts(self) -> Sequence[Readout]:
        return ()

    def create_simulation(self) -> Simulation | None:
        """One simulation instance per connected browser. ``None`` = static page."""
        return None

    def default_parameters(self) -> dict[str, Any]:
        return {c.key: c.default for c in self.controls}

    def as_dict(self) -> dict[str, Any]:
        """The JSON handed to the browser; the UI is generated from exactly this."""
        return {
            "slug": self.slug,
            "title": self.title,
            "tagline": self.tagline,
            "topics": list(self.topics),
            "status": self.status,
            "controls": [c.as_dict() for c in self.controls],
            "readouts": [r.as_dict() for r in self.readouts],
            "clientModule": self.client_module,
        }


class SimulationDemo(Demo):
    """A demo backed by a live server-side simulation.

    Subclasses set the metadata, list their controls and readouts, and return a
    :class:`Simulation` from :meth:`build_simulation`. Everything else - the
    page, the panel, the WebSocket, the markdown - is handled for them.
    """

    status: Status = "ready"

    @property
    def client_module(self) -> str | None:
        if self.static_dir is None:
            return None
        entry = self.static_dir / f"{self.slug}.js"
        return f"/demos/{self.slug}/static/{entry.name}" if entry.is_file() else None

    @abstractmethod
    def build_simulation(self) -> Simulation:
        """Construct a fresh simulation in its default state."""

    def create_simulation(self) -> Simulation:
        simulation = self.build_simulation()
        simulation.apply_controls(self.default_parameters())
        return simulation


class PlannedDemo(Demo):
    """A demo that exists as prose but not yet as code.

    These are listed on the index page as unfinished on purpose: the roadmap is
    part of the teaching material, and a greyed-out card is honest in a way that
    a hidden TODO is not.
    """

    status: Status = "planned"

    def __init__(
        self,
        slug: str,
        title: str,
        tagline: str,
        topics: tuple[str, ...],
        order: int,
        content_dir: Path,
    ) -> None:
        self.slug = slug
        self.title = title
        self.tagline = tagline
        self.topics = topics
        self.order = order
        self._content_dir = content_dir

    @property
    def content_dir(self) -> Path:
        return self._content_dir

    @property
    def explanation_path(self) -> Path:
        return self._content_dir / f"{self.slug}.md"

    @property
    def notes_path(self) -> Path | None:
        return None

    @property
    def static_dir(self) -> Path | None:
        return None
