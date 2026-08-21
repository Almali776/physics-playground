"""The demo framework.

A demo is three things:

1. :class:`~playground.core.demo.Demo` - metadata, the knobs it offers, the
   numbers it reports, and where its prose lives.
2. :class:`~playground.core.simulation.Simulation` - the physics, in plain
   Python/NumPy with no web concepts anywhere in it.
3. A small ES module in the demo's ``static/`` directory that draws snapshots
   onto a canvas.

The web layer knows only these interfaces, which is what keeps demo number ten
from touching any file written for demo number one.
"""

from playground.core.demo import Control, Demo, PlannedDemo, Readout, SimulationDemo
from playground.core.simulation import Simulation

__all__ = [
    "Control",
    "Demo",
    "PlannedDemo",
    "Readout",
    "Simulation",
    "SimulationDemo",
]
