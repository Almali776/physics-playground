"""The physics side of the contract.

A :class:`Simulation` is pure physics: it knows about particles, forces and
time, and nothing at all about HTTP, JSON or browsers. That separation is what
makes the physics testable with plain pytest (see ``tests/``) and what lets a
student read the model without wading through web code.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Simulation(ABC):
    """A stateful model advanced in small time steps.

    Lifecycle, per connected browser::

        sim = demo.create_simulation()
        sim.apply_controls({...})     # whenever a knob moves
        sim.advance(seconds)          # once per frame
        payload = sim.snapshot()      # -> JSON -> canvas
    """

    #: How much simulated time one second of wall-clock time represents.
    #: Reported to the client so the page can label its own time axis.
    time_scale: float = 1.0

    @abstractmethod
    def apply_controls(self, values: dict[str, Any]) -> None:
        """Take new knob values. Called with a partial dict - only what changed.

        Implementations must tolerate unknown keys (a stale browser tab) and
        must clamp anything that could destabilise the integrator.
        """

    @abstractmethod
    def advance(self, elapsed: float) -> None:
        """Advance the model by ``elapsed`` seconds of wall-clock time.

        Sub-stepping is the implementation's business: a stable integrator
        usually needs a smaller step than one animation frame.
        """

    @abstractmethod
    def snapshot(self) -> dict[str, Any]:
        """Serialisable state for one frame.

        Convention, so that the generic front-end code can do its half of the
        work without knowing which demo it is talking to::

            {
              "readouts": {<readout key>: float, ...},   # rendered by the panel
              ...                                        # anything else is the
                                                         # demo's own business
            }
        """

    def reset(self) -> None:
        """Return to the initial state. Optional; the default does nothing."""

    def close(self) -> None:
        """Release resources when the browser disconnects. Optional."""
