"""Declaration for the template demo. Copy, rename, replace.

Everything the site shows - the page, the sliders, the readout table, the
WebSocket endpoint - is generated from what you write here.
"""

from __future__ import annotations

from playground.core.demo import Control, Readout, SimulationDemo
from playground.demos._template.simulation import TemplateSimulation


class TemplateDemo(SimulationDemo):
    # The slug is the URL, the name of the JS file, and the key everything else
    # is looked up by. Keep it hyphenated and unique.
    slug = "template"
    title = "Template Demo"
    tagline = "A mass on a spring. Copy this directory to start a real demo."
    topics = ("mechanics",)
    order = 999

    @property
    def controls(self) -> tuple[Control, ...]:
        return (
            Control(
                key="stiffness",
                label="Spring constant",
                minimum=1.0,
                maximum=100.0,
                step=1.0,
                default=20.0,
                unit="N/m",
                group="The spring",
                help="Stiffer spring, shorter period.",
            ),
            Control(
                key="mass",
                label="Mass",
                minimum=0.1,
                maximum=5.0,
                step=0.1,
                default=1.0,
                unit="kg",
                group="The spring",
            ),
            Control(
                key="damping",
                label="Damping",
                minimum=0.0,
                maximum=5.0,
                step=0.1,
                default=0.2,
                unit="kg/s",
                group="The spring",
            ),
        )

    @property
    def readouts(self) -> tuple[Readout, ...]:
        return (
            Readout(key="position", label="Displacement", unit="m", digits=3),
            Readout(key="energy", label="Total energy", unit="J", digits=4),
            Readout(
                key="period",
                label="Predicted period",
                unit="s",
                digits=3,
                origin="predicted",
                help="2*pi*sqrt(m/k), for comparison with what you can time on screen.",
            ),
        )

    def build_simulation(self) -> TemplateSimulation:
        return TemplateSimulation()


DEMO = TemplateDemo()
