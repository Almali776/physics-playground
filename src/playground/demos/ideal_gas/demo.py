"""Declaration of the ideal gas demo: its knobs, its readouts, its identity.

No HTML, no routes. The control panel, the readout table and the WebSocket
endpoint are all generated from what this file declares.
"""

from __future__ import annotations

from playground.core.demo import Control, Readout, SimulationDemo
from playground.core.units import NOBLE_GASES
from playground.demos.ideal_gas.simulation import IdealGasSimulation

_GAS_OPTIONS = [
    {"value": key, "label": f"{label} ({mass:.0f} u)"}
    for key, (label, mass, _radius) in NOBLE_GASES.items()
]


class IdealGasDemo(SimulationDemo):
    slug = "ideal-gas"
    title = "The Ideal Gas"
    tagline = (
        "Turn the knobs on a box of atoms and watch $PV = Nk_BT$ hold itself up - "
        "with the pressure measured from the particles, not assumed."
    )
    topics = ("thermodynamics", "statistical mechanics")
    order = 10

    @property
    def controls(self) -> tuple[Control, ...]:
        return (
            Control(
                key="box_width",
                label="Container width",
                kind="slider",
                minimum=6.0,
                maximum=26.0,
                step=0.5,
                default=20.0,
                unit="nm",
                group="The container",
                help=(
                    "Drives the piston on the right-hand wall. Squeeze the box and "
                    "the same atoms hit the walls more often: the pressure rises "
                    "because the volume fell, not because you asked for it."
                ),
            ),
            Control(
                key="particle_count",
                label="Number of atoms",
                kind="slider",
                minimum=2,
                maximum=300,
                step=1,
                default=120,
                unit="",
                group="The gas",
                help="N in the ideal gas law. Doubling it doubles the pressure at fixed T and V.",
            ),
            Control(
                key="temperature",
                label="Target temperature",
                kind="slider",
                minimum=20.0,
                maximum=1200.0,
                step=10.0,
                default=300.0,
                unit="K",
                group="The gas",
                help=(
                    "Temperature is not a separate substance: it is the average "
                    "kinetic energy. Raise it and the atoms simply move faster."
                ),
            ),
            Control(
                key="species",
                label="Gas",
                kind="select",
                default="ar",
                options=_GAS_OPTIONS,
                group="The gas",
                help=(
                    "All four gases obey the same law. At equal temperature the "
                    "heavier atoms move more slowly - and exert the same pressure."
                ),
            ),
            Control(
                key="atom_size",
                label="Atom size",
                kind="slider",
                minimum=0.03,
                maximum=0.25,
                step=0.01,
                default=0.06,
                unit="nm",
                group="Assumptions",
                help=(
                    "An ideal gas is one whose particles take up no room at all. "
                    "At the default the atoms cover well under 1% of the box and the "
                    "law holds to within the noise. Wind this up to 0.19 nm - argon's "
                    "real van der Waals radius - and watch P·V climb above Nk_BT with "
                    "N, V and T all untouched. That gap is the ancestor of van der "
                    "Waals' b."
                ),
            ),
            Control(
                key="thermostat",
                label="Thermostat (isothermal)",
                kind="toggle",
                default=True,
                group="Assumptions",
                help=(
                    "On, the walls hold the gas at the target temperature and a "
                    "compression is isothermal. Off, the box is insulated and "
                    "compressing it heats the gas: the piston does work on it."
                ),
            ),
            Control(
                key="collisions",
                label="Atom-atom collisions",
                kind="toggle",
                default=True,
                group="Assumptions",
                help=(
                    "The textbook ideal gas has none: its particles are points that "
                    "pass through each other. Switch them off and watch how little "
                    "the pressure cares."
                ),
            ),
            Control(
                key="speed",
                label="Simulation speed",
                kind="slider",
                minimum=0.25,
                maximum=3.0,
                step=0.25,
                default=1.0,
                unit="x",
                group="View",
                help="Wall-clock pacing only. It changes nothing about the physics.",
            ),
        )

    @property
    def readouts(self) -> tuple[Readout, ...]:
        return (
            Readout(
                key="pressure_measured",
                label="Pressure, measured",
                unit="MPa",
                digits=3,
                origin="measured",
                help="Momentum actually delivered to the walls, per unit area per unit time.",
            ),
            Readout(
                key="pressure_ideal",
                label="Pressure, predicted",
                unit="MPa",
                digits=3,
                origin="predicted",
                help="Nk_BT/V, straight from the ideal gas law. Compare it with the line above.",
            ),
            Readout(
                key="pressure_real",
                label="Pressure, hard-disk prediction",
                unit="MPa",
                digits=3,
                origin="predicted",
                help=(
                    "What the law predicts once the atoms are allowed to occupy space. "
                    "Identical to the ideal prediction when they are small; the one the "
                    "measurement follows when they are not."
                ),
            ),
            Readout(
                key="packing",
                label="Box covered by atoms",
                unit="%",
                digits=2,
                origin="setting",
                help=(
                    "How far this gas is from ideal. An ideal gas sits at zero: "
                    "every deviation from PV = Nk_BT below is an expansion in this number."
                ),
            ),
            Readout(
                key="temperature",
                label="Temperature, measured",
                unit="K",
                digits=1,
                origin="measured",
                help="From equipartition: T = m<v^2>/2k_B in two dimensions.",
            ),
            Readout(
                key="v_rms",
                label="Root-mean-square speed",
                unit="m/s",
                digits=0,
                origin="measured",
            ),
            Readout(
                key="particle_count",
                label="Atoms, N",
                unit="",
                digits=0,
                origin="setting",
            ),
            Readout(
                key="area",
                label="Area, V",
                unit="nm²",
                digits=1,
                origin="setting",
                help="A two-dimensional box, so 'volume' is an area.",
            ),
            Readout(
                key="density",
                label="Number density, N/V",
                unit="nm⁻²",
                digits=3,
                origin="setting",
            ),
            Readout(
                key="kinetic_energy",
                label="Mean kinetic energy",
                unit="zJ",
                digits=4,
                origin="measured",
                help="Equal to k_B T per atom in two dimensions.",
            ),
        )

    def build_simulation(self) -> IdealGasSimulation:
        return IdealGasSimulation()


DEMO = IdealGasDemo()
