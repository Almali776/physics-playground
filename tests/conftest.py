"""Shared test helpers.

The physics tests drive simulations directly, with no web server involved -
which is only possible because ``Simulation`` has no idea the web exists.
"""

from __future__ import annotations

import pytest

from playground.core.simulation import Simulation
from playground.demos.ideal_gas.simulation import (
    PICOSECONDS_PER_SECOND,
    IdealGasSimulation,
)


def run_for(simulation: Simulation, picoseconds: float, chunk: float = 1.0) -> None:
    """Advance ``simulation`` by a span of *simulated* time.

    ``advance`` takes wall-clock seconds and caps the work it will do per call,
    so tests convert and step in chunks rather than asking for it all at once.
    """
    seconds_per_chunk = chunk / PICOSECONDS_PER_SECOND
    for _ in range(int(picoseconds / chunk)):
        simulation.advance(seconds_per_chunk)


def average_pressure(gas: IdealGasSimulation, picoseconds: float = 200.0) -> float:
    """Mean measured pressure over a span of simulated time.

    Pressure is counted from individual wall impacts, so a single reading
    carries real sampling noise - roughly 10% with a few hundred atoms. That
    fluctuation is physics, not a defect (it is one of the things the demo
    teaches), but a test that asserts on one instantaneous reading is a test
    that will fail on a Tuesday. Averaging is the correct way to sharpen it.
    """
    samples = []
    for _ in range(int(picoseconds)):
        run_for(gas, 1.0)
        samples.append(gas.pressure())
    return sum(samples) / len(samples)


@pytest.fixture
def gas() -> IdealGasSimulation:
    """A gas in its default state, ready to be given controls."""
    return IdealGasSimulation(seed=20250820)


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from playground.app import app

    with TestClient(app) as test_client:
        yield test_client
