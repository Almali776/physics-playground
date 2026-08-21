"""Physics for the template demo: one mass on a spring.

Kept deliberately short. Copy it, delete the spring, write your own model. The
only rule is the one this file obeys: nothing here imports anything from
``playground.web``. The physics must be runnable, and testable, on its own.
"""

from __future__ import annotations

import math
from typing import Any

from playground.core.simulation import Simulation

#: Integrator step in seconds. Small compared with the shortest period you
#: intend to support.
TIME_STEP = 1.0e-3


class TemplateSimulation(Simulation):
    """A damped harmonic oscillator, integrated with velocity Verlet."""

    def __init__(self) -> None:
        self._stiffness = 20.0     # N/m
        self._mass = 1.0           # kg
        self._damping = 0.2        # kg/s
        self._position = 1.0       # m
        self._velocity = 0.0       # m/s

    # -- Simulation interface ---------------------------------------------

    def apply_controls(self, values: dict[str, Any]) -> None:
        # Tolerate unknown keys: a stale browser tab may send anything.
        if "stiffness" in values:
            self._stiffness = max(float(values["stiffness"]), 0.1)
        if "mass" in values:
            self._mass = max(float(values["mass"]), 0.05)
        if "damping" in values:
            self._damping = max(float(values["damping"]), 0.0)

    def advance(self, elapsed: float) -> None:
        for _ in range(max(int(elapsed / TIME_STEP), 1)):
            self._step(TIME_STEP)

    def reset(self) -> None:
        self._position, self._velocity = 1.0, 0.0

    def snapshot(self) -> dict[str, Any]:
        energy = 0.5 * self._mass * self._velocity**2 + 0.5 * self._stiffness * self._position**2
        return {
            "position": round(self._position, 4),
            "readouts": {
                "position": round(self._position, 3),
                "energy": round(energy, 4),
                "period": round(2 * math.pi * math.sqrt(self._mass / self._stiffness), 3),
            },
        }

    # -- Physics -----------------------------------------------------------

    def _step(self, dt: float) -> None:
        acceleration = self._acceleration(self._position, self._velocity)
        self._position += self._velocity * dt + 0.5 * acceleration * dt * dt
        next_acceleration = self._acceleration(self._position, self._velocity)
        self._velocity += 0.5 * (acceleration + next_acceleration) * dt

    def _acceleration(self, position: float, velocity: float) -> float:
        return (-self._stiffness * position - self._damping * velocity) / self._mass
