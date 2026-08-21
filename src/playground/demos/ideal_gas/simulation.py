"""A two-dimensional gas of hard disks in a box with a movable piston.

Pure physics: no web, no JSON, no framework. Everything here can be driven from
a plain Python prompt or a test, which is exactly what ``tests/`` does.

The model
---------
* ``N`` disks of mass ``m`` move ballistically between collisions.
* Walls are perfectly elastic; the right-hand wall is a piston that can be
  driven in or out, doing work on the gas when it moves.
* Disk-disk collisions are elastic and instantaneous, and can be switched off -
  the textbook ideal gas has *no* interactions at all, and being able to see
  that assumption removed is worth a control of its own.
* An optional Berendsen thermostat holds the temperature, turning a compression
  from adiabatic into isothermal.

Pressure is not assumed, it is *measured*: the simulation adds up the momentum
the particles actually deliver to the walls and divides by area and time. The
whole point of the demo is that this measured number matches $Nk_BT/V$ without
ever having been told to.

All quantities are in molecular units (nm, ps, u) - see
:mod:`playground.core.units`.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from playground.core.simulation import Simulation
from playground.core.units import (
    BOLTZMANN,
    ENERGY_TO_ZJ,
    NOBLE_GASES,
    NOMINAL_DEPTH_NM,
    PRESSURE_TO_MPA,
    SPEED_TO_M_PER_S,
)

#: Integrator step, in picoseconds. Small enough that a fast particle moves a
#: small fraction of its own radius per step, so no collision is stepped over.
TIME_STEP = 0.02

#: Picoseconds of simulated time per second of wall-clock time at speed 1.
#: Chosen so a particle crosses the box in a few seconds: fast enough to look
#: alive, slow enough to follow one particle with your eyes.
PICOSECONDS_PER_SECOND = 10.0

#: Ceiling on the work done for a single frame, so a slow client degrades into
#: slow motion rather than into an unresponsive server.
MAX_STEPS_PER_FRAME = 60

#: How fast the piston is allowed to travel, in nm/ps. Comparable to thermal
#: speeds, which is what makes adiabatic heating visible when you compress.
PISTON_SPEED = 0.25

#: Fixed height of the container, in nm. Only the width is under student control.
BOX_HEIGHT = 16.0

#: Hard-sphere radius of an atom, in nm, and the single most important number in
#: this file.
#:
#: An ideal gas is one whose particles occupy no space. Give the atoms their real
#: van der Waals radii (argon is 0.188 nm) in a box this small and they cover 4%
#: of it at the default settings and 11% when compressed - at which point the gas
#: is measurably *not* ideal: $PV$ climbs 17% during an isothermal compression,
#: and the demo disproves the law it is named after.
#:
#: There is no way around that trade-off, only a choice about where to sit on it.
#: Both corrections (see `hard_disk_factor`) depend on the atoms' size *in
#: pixels*, because the packing fraction and the surface-to-area ratio are both
#: dimensionless - making the box bigger in nm changes nothing. At this radius
#: the atoms are a couple of pixels across, the gas is ideal to under 2%, and the
#: residual is smaller than the sampling noise on the pressure itself.
#:
#: The size is a control, so a student can wind it up to argon's real 0.19 nm and
#: watch the ideal gas law break in a way the hard-disk readout predicts to
#: better than one per cent.
DEFAULT_ATOM_RADIUS = 0.06

#: Impulse is collected in windows this long (ps) before being folded into the
#: running average; a single frame contains far too few wall hits to mean
#: anything.
PRESSURE_WINDOW = 0.5

#: Time constant (ps) of the running average over those windows. Pressure is a
#: rate, and a rate has to be counted over a while: at these densities a box
#: delivers a few tens of wall impacts per picosecond, so averaging over ~20 ps
#: is what brings the sampling noise down to a few per cent. Shorter looks
#: responsive and reports nonsense; longer is more accurate but feels dead under
#: the student's hand.
PRESSURE_TAU = 30.0

#: Berendsen coupling time, in ps.
THERMOSTAT_TAU = 0.8

SPEED_BINS = 28


class IdealGasSimulation(Simulation):
    """Hard disks in a box, with measured pressure and temperature."""

    def __init__(self, *, seed: int = 12345) -> None:
        self._rng = np.random.default_rng(seed)

        # --- settings, all replaced by apply_controls() before first use ---
        self._species = "ar"
        self._mass = NOBLE_GASES["ar"][1]
        self._radius = DEFAULT_ATOM_RADIUS
        self._target_temperature = 300.0
        self._target_width = 20.0
        self._collisions = True
        self._thermostat = True
        self._speed = 1.0

        # --- state ---
        self._width = self._target_width
        self._piston_velocity = 0.0
        self._positions = np.zeros((0, 2))
        self._velocities = np.zeros((0, 2))
        #: Upper-triangle pair indices, rebuilt only when N changes.
        self._pairs: tuple[np.ndarray, np.ndarray] = np.triu_indices(0, k=1)

        # --- pressure accounting ---
        self._impulse = 0.0          # u nm/ps delivered to the walls
        self._impulse_time = 0.0     # ps over which it was collected
        self._pressure = 0.0         # u/ps^2, smoothed

        self._populate(120)

    # -- Simulation interface ---------------------------------------------

    @property
    def time_scale(self) -> float:  # type: ignore[override]
        return PICOSECONDS_PER_SECOND * self._speed

    def apply_controls(self, values: dict[str, Any]) -> None:
        if "species" in values:
            self._set_species(str(values["species"]))
        if "temperature" in values:
            self._target_temperature = float(np.clip(values["temperature"], 5.0, 2000.0))
        if "box_width" in values:
            self._target_width = float(np.clip(values["box_width"], 6.0, 26.0))
        if "atom_size" in values:
            self._radius = float(np.clip(values["atom_size"], 0.03, 0.30))
        if "collisions" in values:
            self._collisions = bool(values["collisions"])
        if "thermostat" in values:
            self._thermostat = bool(values["thermostat"])
        if "speed" in values:
            self._speed = float(np.clip(values["speed"], 0.1, 3.0))
        if "particle_count" in values:
            self._set_count(int(values["particle_count"]))

    def advance(self, elapsed: float) -> None:
        simulated = elapsed * PICOSECONDS_PER_SECOND * self._speed
        steps = min(int(simulated / TIME_STEP), MAX_STEPS_PER_FRAME)
        for _ in range(max(steps, 1)):
            self._step(TIME_STEP)

    def reset(self) -> None:
        count = len(self._positions)
        self._width = self._target_width
        self._pressure = 0.0
        self._impulse = self._impulse_time = 0.0
        self._populate(count)

    def snapshot(self) -> dict[str, Any]:
        temperature = self.temperature()
        area = self.area()
        count = len(self._positions)

        pressure_measured = self._pressure / NOMINAL_DEPTH_NM * PRESSURE_TO_MPA
        pressure_ideal_2d = count * BOLTZMANN * temperature / area if area else 0.0
        pressure_ideal = pressure_ideal_2d / NOMINAL_DEPTH_NM * PRESSURE_TO_MPA
        pressure_real = pressure_ideal * self.hard_disk_factor()

        speeds = np.linalg.norm(self._velocities, axis=1) if count else np.zeros(0)
        v_rms = float(np.sqrt(np.mean(speeds**2))) if count else 0.0

        return {
            "box": {"width": round(self._width, 3), "height": BOX_HEIGHT},
            "radius": round(self._radius, 3),
            "particles": self._particle_payload(speeds, v_rms),
            "histogram": self._speed_histogram(speeds, temperature),
            "equation": {
                # P*A and N*k_B*T are both energies; showing them side by side
                # is the ideal gas law with the numbers filled in.
                "pressureArea": round(self._pressure * area * ENERGY_TO_ZJ, 3),
                "thermalEnergy": round(
                    count * BOLTZMANN * temperature * ENERGY_TO_ZJ, 3
                ),
            },
            "readouts": {
                "temperature": round(temperature, 1),
                "pressure_measured": round(pressure_measured, 3),
                "pressure_ideal": round(pressure_ideal, 3),
                "pressure_real": round(pressure_real, 3),
                "packing": round(100.0 * self.packing_fraction(), 2),
                "particle_count": count,
                "area": round(area, 1),
                "density": round(count / area, 3) if area else 0.0,
                "v_rms": round(v_rms * SPEED_TO_M_PER_S, 0),
                "kinetic_energy": round(
                    BOLTZMANN * temperature * ENERGY_TO_ZJ, 4
                ),
            },
        }

    # -- Physics -----------------------------------------------------------

    def _step(self, dt: float) -> None:
        self._move_piston(dt)
        self._positions += self._velocities * dt
        self._bounce_off_walls()
        if self._collisions:
            self._resolve_collisions()
        if self._thermostat:
            self._apply_thermostat(dt)
        self._accumulate_pressure(dt)

    def _move_piston(self, dt: float) -> None:
        """Drive the right-hand wall towards its target at a finite speed.

        A finite speed is what makes this a *physical* piston: it transfers
        momentum to the particles it meets, so compressing the gas with the
        thermostat off heats it, exactly as an adiabatic compression should.
        """
        gap = self._target_width - self._width
        if abs(gap) < 1e-9:
            self._piston_velocity = 0.0
            return
        travel = math.copysign(min(abs(gap), PISTON_SPEED * dt), gap)
        self._piston_velocity = travel / dt
        self._width += travel

    def _bounce_off_walls(self) -> None:
        r = self._radius
        pos, vel = self._positions, self._velocities
        impulse = 0.0

        # Left wall (fixed).
        hit = pos[:, 0] < r
        if hit.any():
            pos[hit, 0] = 2 * r - pos[hit, 0]
            impulse += 2 * self._mass * float(np.abs(vel[hit, 0]).sum())
            vel[hit, 0] = np.abs(vel[hit, 0])

        # Right wall (the piston). Reflecting in the wall's frame adds 2*u to
        # the particle's velocity, which is how the piston does work on the gas.
        limit = self._width - r
        hit = pos[:, 0] > limit
        if hit.any():
            u = self._piston_velocity
            pos[hit, 0] = 2 * limit - pos[hit, 0]
            incoming = vel[hit, 0]
            outgoing = -incoming + 2 * u
            impulse += self._mass * float(np.abs(outgoing - incoming).sum())
            vel[hit, 0] = outgoing

        # Floor and ceiling (fixed).
        hit = pos[:, 1] < r
        if hit.any():
            pos[hit, 1] = 2 * r - pos[hit, 1]
            impulse += 2 * self._mass * float(np.abs(vel[hit, 1]).sum())
            vel[hit, 1] = np.abs(vel[hit, 1])

        hit = pos[:, 1] > BOX_HEIGHT - r
        if hit.any():
            pos[hit, 1] = 2 * (BOX_HEIGHT - r) - pos[hit, 1]
            impulse += 2 * self._mass * float(np.abs(vel[hit, 1]).sum())
            vel[hit, 1] = -np.abs(vel[hit, 1])

        # A fast piston can outrun a particle; keep everything inside the box.
        np.clip(pos[:, 0], r, max(limit, r), out=pos[:, 0])
        np.clip(pos[:, 1], r, BOX_HEIGHT - r, out=pos[:, 1])

        self._impulse += impulse

    def _resolve_collisions(self) -> None:
        """Elastic collisions between equal-mass disks.

        Straight O(N^2) pair search - every pair, every step. With N in the
        hundreds NumPy does this in a fraction of a millisecond and the code
        stays something a student can read; a spatial hash would be faster and
        much harder to believe.

        The pair index arrays are built once per change of N rather than per
        step, and only the upper triangle is ever materialised: testing each
        pair once instead of twice is the difference between 30 frames a second
        and 8.
        """
        count = len(self._positions)
        if count < 2:
            return

        pos, vel = self._positions, self._velocities
        diameter = 2 * self._radius
        rows, cols = self._pairs

        dx = pos[rows, 0] - pos[cols, 0]
        dy = pos[rows, 1] - pos[cols, 1]
        touching = (dx * dx + dy * dy) < diameter * diameter
        if not touching.any():
            return

        for i, j in zip(rows[touching], cols[touching]):
            normal = pos[i] - pos[j]
            distance = float(np.hypot(*normal))
            if distance == 0.0:  # perfectly coincident: nudge them apart
                normal = self._rng.normal(size=2)
                distance = float(np.hypot(*normal))
            normal /= distance

            approach = float(np.dot(vel[i] - vel[j], normal))
            if approach < 0.0:  # only if they are closing in
                vel[i] -= approach * normal
                vel[j] += approach * normal

            # Push them apart so the pair cannot stay stuck together and
            # exchange velocities again on the next step.
            overlap = diameter - distance
            if overlap > 0.0:
                pos[i] += 0.5 * overlap * normal
                pos[j] -= 0.5 * overlap * normal

    def _apply_thermostat(self, dt: float) -> None:
        """Berendsen velocity rescaling towards the requested temperature."""
        current = self.temperature()
        if current <= 0.0:
            return
        factor = math.sqrt(
            max(1.0 + (dt / THERMOSTAT_TAU) * (self._target_temperature / current - 1.0), 0.0)
        )
        self._velocities *= float(np.clip(factor, 0.9, 1.1))

    def _accumulate_pressure(self, dt: float) -> None:
        """Turn accumulated wall impulse into a smoothed pressure.

        In two dimensions pressure is force per unit *length*, so the impulse is
        divided by the perimeter. :data:`NOMINAL_DEPTH_NM` later turns that into
        something quotable in megapascals.
        """
        self._impulse_time += dt
        if self._impulse_time < PRESSURE_WINDOW:
            return
        perimeter = 2.0 * (self._width + BOX_HEIGHT)
        instantaneous = self._impulse / (self._impulse_time * perimeter)
        # Exponential smoothing with a time constant in simulated time, so the
        # averaging is a fixed physical duration rather than a fixed number of
        # windows - it means what it means regardless of the window length.
        weight = 1.0 - math.exp(-self._impulse_time / PRESSURE_TAU)
        self._pressure = (
            instantaneous
            if self._pressure == 0.0
            else (1.0 - weight) * self._pressure + weight * instantaneous
        )
        self._impulse = 0.0
        self._impulse_time = 0.0

    # -- Derived quantities -------------------------------------------------

    def temperature(self) -> float:
        """Kinetic temperature from equipartition in two dimensions.

        Two degrees of freedom per particle give $\\langle E_k \\rangle = k_B T$,
        hence $T = m \\langle v^2 \\rangle / 2k_B$. Note the 2 - the familiar 3
        belongs to three dimensions.
        """
        if len(self._velocities) == 0:
            return 0.0
        mean_square = float(np.mean(np.einsum("ij,ij->i", self._velocities, self._velocities)))
        return self._mass * mean_square / (2.0 * BOLTZMANN)

    def area(self) -> float:
        return self._width * BOX_HEIGHT

    def pressure(self) -> float:
        """Measured pressure in u/ps^2 (force per unit length)."""
        return self._pressure

    def packing_fraction(self) -> float:
        """Fraction of the container actually covered by atoms.

        The one number that says how far from ideal this gas is. An ideal gas
        has zero; everything below is an expansion in this quantity.
        """
        area = self.area()
        if area <= 0.0:
            return 0.0
        return len(self._positions) * math.pi * self._radius**2 / area

    def hard_disk_factor(self) -> float:
        """The compressibility factor $Z = PV/Nk_BT$ for disks of finite size.

        Two corrections, both of which vanish as the atoms shrink:

        * **Excluded area.** Disks cannot overlap, so each one denies its
          neighbours a patch of the box. Henderson's equation of state,
          $Z = (1 + \\phi^2/8)/(1 - \\phi)^2$, is accurate for hard disks well
          past any density reachable here. This is the two-dimensional ancestor
          of the $b$ in van der Waals.
        * **Wall exclusion.** A disk's *centre* cannot come closer to the wall
          than its radius, so the centres live in a slightly smaller box than
          the one whose area and perimeter the pressure is divided by.

        Multiply $Nk_BT/A$ by this and you get the pressure the walls actually
        feel - to better than a per cent, which is why the demo can show it
        beside the measurement and let the student judge.
        """
        phi = self.packing_fraction()
        excluded = (1.0 + phi * phi / 8.0) / (1.0 - phi) ** 2 if phi < 0.9 else 1.0

        radius = self._radius
        inner_width = max(self._width - 2 * radius, 1e-9)
        inner_height = max(BOX_HEIGHT - 2 * radius, 1e-9)
        wall = (self.area() / (inner_width * inner_height)) * (
            (inner_width + inner_height) / (self._width + BOX_HEIGHT)
        )
        return excluded * wall

    # -- Set-up -------------------------------------------------------------

    def _set_species(self, key: str) -> None:
        """Change the gas. This sets the *mass* only.

        Size is a separate control, because size is the thing that decides
        whether the gas is ideal and mass is the thing that decides how fast it
        moves. Tangling them would mean switching from helium to krypton
        silently changed the ideality of the gas as well as its speed, and the
        student would have no way to tell the two effects apart.
        """
        if key not in NOBLE_GASES or key == self._species:
            return
        mass = NOBLE_GASES[key][1]
        # Keep the temperature, not the speeds: a heavier atom at the same
        # temperature simply moves more slowly.
        temperature = self.temperature()
        self._species = key
        if len(self._velocities) and temperature > 0.0:
            self._velocities *= math.sqrt(self._mass / mass)
        self._mass = mass

    def _set_count(self, count: int) -> None:
        count = int(np.clip(count, 2, 300))
        current = len(self._positions)
        if count == current:
            return
        if count < current:
            self._positions = self._positions[:count].copy()
            self._velocities = self._velocities[:count].copy()
        else:
            extra = count - current
            temperature = self.temperature() or self._target_temperature
            self._positions = np.vstack([self._positions, self._random_positions(extra)])
            self._velocities = np.vstack(
                [self._velocities, self._maxwell_velocities(extra, temperature)]
            )
        self._pairs = np.triu_indices(count, k=1)

    def _populate(self, count: int) -> None:
        self._positions = self._random_positions(count)
        self._velocities = self._maxwell_velocities(count, self._target_temperature)
        self._pairs = np.triu_indices(count, k=1)

    def _random_positions(self, count: int) -> np.ndarray:
        r = self._radius
        return np.column_stack(
            [
                self._rng.uniform(r, max(self._width - r, r + 1e-3), count),
                self._rng.uniform(r, BOX_HEIGHT - r, count),
            ]
        )

    def _maxwell_velocities(self, count: int, temperature: float) -> np.ndarray:
        """Draw velocities from the Maxwell-Boltzmann distribution.

        Each Cartesian component is Gaussian with variance $k_BT/m$; the speed
        distribution that emerges from that is the Maxwell-Boltzmann curve drawn
        alongside the histogram on the page.
        """
        sigma = math.sqrt(BOLTZMANN * max(temperature, 1.0) / self._mass)
        velocities = self._rng.normal(0.0, sigma, size=(count, 2))
        if count > 1:  # no net drift: the box should not wander
            velocities -= velocities.mean(axis=0)
        return velocities

    # -- Snapshot helpers ---------------------------------------------------

    def _particle_payload(self, speeds: np.ndarray, v_rms: float) -> dict[str, Any]:
        if not len(self._positions):
            return {"x": [], "y": [], "speed": []}
        scale = 2.0 * v_rms if v_rms > 0 else 1.0
        return {
            # Two decimals is 10 pm of precision on a 20 nm box - far finer than
            # a screen pixel, and it keeps each frame a few kilobytes.
            "x": np.round(self._positions[:, 0], 2).tolist(),
            "y": np.round(self._positions[:, 1], 2).tolist(),
            "speed": np.round(np.clip(speeds / scale, 0.0, 1.0), 2).tolist(),
        }

    def _speed_histogram(self, speeds: np.ndarray, temperature: float) -> dict[str, Any]:
        """Measured speed distribution plus the theoretical curve to compare it to."""
        if not len(speeds) or temperature <= 0.0:
            return {"edges": [], "counts": [], "theory": []}

        sigma = math.sqrt(BOLTZMANN * temperature / self._mass)
        top = 3.5 * sigma
        counts, edges = np.histogram(speeds, bins=SPEED_BINS, range=(0.0, top), density=True)
        centres = 0.5 * (edges[:-1] + edges[1:])
        # Maxwell-Boltzmann in two dimensions: f(v) = (v/sigma^2) exp(-v^2/2sigma^2)
        theory = centres / sigma**2 * np.exp(-(centres**2) / (2.0 * sigma**2))
        return {
            "edges": np.round(edges * SPEED_TO_M_PER_S, 1).tolist(),
            "counts": np.round(counts, 5).tolist(),
            "theory": np.round(theory, 5).tolist(),
        }
