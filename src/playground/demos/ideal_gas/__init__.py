"""Ideal gas demo.

``DEMO`` is the only name the rest of the application looks for.
"""

from playground.demos.ideal_gas.demo import DEMO, IdealGasDemo
from playground.demos.ideal_gas.simulation import IdealGasSimulation

__all__ = ["DEMO", "IdealGasDemo", "IdealGasSimulation"]
