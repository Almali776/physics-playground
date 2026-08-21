"""The physics of the ideal gas demo, tested as physics.

These tests are the reason the simulation is a plain class with no web
dependencies: the ideal gas law is checked by running the model, not by
scraping a page.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from playground.core.units import BOLTZMANN, NOBLE_GASES
from playground.demos.ideal_gas.simulation import BOX_HEIGHT, IdealGasSimulation

from conftest import average_pressure, run_for

#: Even after averaging, pressure is a sampled quantity with a few hundred
#: atoms; the comparisons below are statistical, not exact.
TOLERANCE = 0.12


def settle(gas: IdealGasSimulation, picoseconds: float = 80.0) -> None:
    run_for(gas, picoseconds)


def ideal_pressure(gas: IdealGasSimulation) -> float:
    """Nk_BT/V in the simulation's own 2D units, for comparison with the measurement."""
    count = len(gas.snapshot()["particles"]["x"])
    return count * BOLTZMANN * gas.temperature() / gas.area()


def test_temperature_matches_the_thermostat_target(gas: IdealGasSimulation) -> None:
    gas.apply_controls({"temperature": 450.0, "thermostat": True, "particle_count": 150})
    settle(gas, 40.0)
    assert gas.temperature() == pytest.approx(450.0, rel=0.05)


def test_measured_pressure_obeys_the_ideal_gas_law(gas: IdealGasSimulation) -> None:
    """The headline claim: P measured from wall impacts equals Nk_BT/V.

    Collisions are switched off here, which is the textbook ideal gas exactly -
    point particles that do not see each other - so the agreement should be
    limited only by counting statistics.
    """
    gas.apply_controls(
        {"particle_count": 200, "temperature": 300.0, "box_width": 20.0, "collisions": False}
    )
    settle(gas)

    measured = average_pressure(gas)
    assert measured == pytest.approx(ideal_pressure(gas), rel=TOLERANCE)


def test_pv_is_constant_under_isothermal_compression(gas: IdealGasSimulation) -> None:
    """The claim the demo is named after, and the one it must not fluff.

    Squeeze the box at fixed N and fixed T and PV must not move. This is a
    regression test: the demo originally gave the atoms their real van der Waals
    radii, which in a box this small made them cover a tenth of it, and PV rose
    17% across the compression while the page insisted it was showing an ideal
    gas.
    """
    gas.apply_controls({"particle_count": 120, "temperature": 300.0, "box_width": 20.0})
    settle(gas, 120.0)
    wide = average_pressure(gas, 200.0) * gas.area()
    assert gas.temperature() == pytest.approx(300.0, rel=0.03)

    gas.apply_controls({"box_width": 8.0})
    settle(gas, 200.0)
    narrow = average_pressure(gas, 200.0) * gas.area()

    assert gas.temperature() == pytest.approx(300.0, rel=0.03)
    assert narrow / wide == pytest.approx(1.0, rel=0.06)


def test_the_default_gas_is_ideal_to_within_the_noise(gas: IdealGasSimulation) -> None:
    """At the default atom size the residual non-ideality must be invisible."""
    gas.apply_controls({"particle_count": 120, "temperature": 300.0, "box_width": 20.0})
    assert gas.packing_fraction() < 0.01
    assert gas.hard_disk_factor() < 1.03


def test_hard_disks_push_the_pressure_above_ideal(gas: IdealGasSimulation) -> None:
    """Give the atoms their real size and the gas stops being ideal.

    Finite disks exclude area from one another, so the measured pressure climbs
    above Nk_BT/V. This is the first term of the virial expansion, and the
    reason van der Waals needed a correction.
    """
    gas.apply_controls(
        {"particle_count": 260, "temperature": 300.0, "box_width": 12.0, "atom_size": 0.19}
    )
    settle(gas)

    measured = average_pressure(gas, 150.0)
    assert measured > ideal_pressure(gas) * 1.20


def test_the_hard_disk_prediction_explains_the_deviation(gas: IdealGasSimulation) -> None:
    """Whenever the ideal law fails here, the demo must be able to say why.

    Nk_BT/V times the hard-disk factor should track the measurement across the
    whole range of atom sizes - including the sizes where the ideal prediction
    is out by a third.
    """
    for size in (0.06, 0.12, 0.19):
        gas.apply_controls(
            {"particle_count": 200, "temperature": 300.0, "box_width": 12.0, "atom_size": size}
        )
        settle(gas, 150.0)
        measured = average_pressure(gas, 150.0)
        predicted = ideal_pressure(gas) * gas.hard_disk_factor()
        assert measured == pytest.approx(predicted, rel=0.08), f"atom size {size} nm"


def test_species_changes_mass_but_not_ideality(gas: IdealGasSimulation) -> None:
    """Size and mass are separate knobs, so switching gas cannot smuggle in a
    change of packing fraction that the student would read as a change in the
    physics."""
    gas.apply_controls({"particle_count": 120, "species": "he", "atom_size": 0.08})
    light = gas.packing_fraction()

    gas.apply_controls({"species": "kr"})
    assert gas.packing_fraction() == pytest.approx(light)


def test_boyle_halving_the_volume_doubles_the_pressure(gas: IdealGasSimulation) -> None:
    """Collisions stay on here, deliberately.

    A compression pumps energy into the x-motion only. Collisions are what share
    it back out over both directions, and an equilibrium law needs an
    equilibrium gas - see the collisionless case below.
    """
    gas.apply_controls(
        {"particle_count": 120, "temperature": 300.0, "box_width": 24.0, "species": "he"}
    )
    settle(gas)
    wide = average_pressure(gas, 150.0)

    gas.apply_controls({"box_width": 12.0})
    settle(gas, 140.0)  # includes the time the piston needs to travel
    narrow = average_pressure(gas, 150.0)

    assert narrow / wide == pytest.approx(2.0, rel=0.15)


def test_a_collisionless_gas_stays_anisotropic_after_compression(
    gas: IdealGasSimulation,
) -> None:
    """The assumption the ideal gas law quietly relies on: equilibrium.

    With atom-atom collisions off there is nothing to redistribute the energy
    the piston put into the x-direction, so the gas keeps pushing harder
    sideways than vertically and PV = Nk_BT no longer holds. This is not a bug
    in the model; it is the reason 'in equilibrium' appears in the statement of
    the law.
    """
    gas.apply_controls(
        {"particle_count": 200, "temperature": 300.0, "box_width": 24.0, "collisions": False}
    )
    settle(gas)
    gas.apply_controls({"box_width": 8.0})
    settle(gas, 200.0)

    measured = average_pressure(gas, 120.0)
    assert measured > ideal_pressure(gas) * 1.15


def test_pressure_scales_with_particle_count(gas: IdealGasSimulation) -> None:
    gas.apply_controls(
        {"particle_count": 100, "temperature": 300.0, "box_width": 20.0, "collisions": False}
    )
    settle(gas)
    few = average_pressure(gas, 150.0)

    gas.apply_controls({"particle_count": 200})
    settle(gas)
    many = average_pressure(gas, 150.0)

    assert many / few == pytest.approx(2.0, rel=0.15)


def test_adiabatic_compression_heats_the_gas(gas: IdealGasSimulation) -> None:
    """With the thermostat off the piston does work on the gas."""
    gas.apply_controls(
        {"particle_count": 200, "temperature": 300.0, "box_width": 24.0, "thermostat": False}
    )
    settle(gas, 30.0)
    before = gas.temperature()

    gas.apply_controls({"box_width": 10.0})
    settle(gas, 90.0)

    assert gas.temperature() > before * 1.2


def test_isothermal_compression_does_not(gas: IdealGasSimulation) -> None:
    gas.apply_controls(
        {"particle_count": 200, "temperature": 300.0, "box_width": 24.0, "thermostat": True}
    )
    settle(gas, 30.0)

    gas.apply_controls({"box_width": 10.0})
    settle(gas, 90.0)

    assert gas.temperature() == pytest.approx(300.0, rel=0.08)


def test_heavier_atoms_are_slower_at_the_same_temperature(gas: IdealGasSimulation) -> None:
    """v_rms should scale as 1/sqrt(m); the pressure should not care at all."""
    gas.apply_controls(
        {"particle_count": 200, "temperature": 300.0, "species": "he", "collisions": False}
    )
    settle(gas)
    light_speed = gas.snapshot()["readouts"]["v_rms"]
    light_pressure = average_pressure(gas, 150.0)

    gas.apply_controls({"species": "kr"})
    settle(gas, 120.0)
    heavy_speed = gas.snapshot()["readouts"]["v_rms"]
    heavy_pressure = average_pressure(gas, 150.0)

    expected = math.sqrt(NOBLE_GASES["kr"][1] / NOBLE_GASES["he"][1])
    assert light_speed / heavy_speed == pytest.approx(expected, rel=0.1)
    assert heavy_pressure == pytest.approx(light_pressure, rel=TOLERANCE)


def test_energy_is_conserved_without_thermostat_or_piston(gas: IdealGasSimulation) -> None:
    """Elastic collisions and fixed walls must not create or destroy energy."""
    gas.apply_controls(
        {
            "particle_count": 150,
            "temperature": 300.0,
            "box_width": 18.0,
            "thermostat": False,
            "collisions": True,
        }
    )
    settle(gas, 20.0)
    before = gas.temperature()
    settle(gas, 120.0)

    assert gas.temperature() == pytest.approx(before, rel=0.05)


def test_no_particle_ever_escapes_the_box(gas: IdealGasSimulation) -> None:
    """Including while the piston is sweeping inwards at full speed."""
    gas.apply_controls({"particle_count": 300, "temperature": 900.0, "box_width": 26.0})
    settle(gas, 20.0)
    gas.apply_controls({"box_width": 6.0})

    for _ in range(120):
        run_for(gas, 1.0)
        snapshot = gas.snapshot()
        x = np.array(snapshot["particles"]["x"])
        y = np.array(snapshot["particles"]["y"])
        width = snapshot["box"]["width"]
        assert x.min() >= -0.05
        assert x.max() <= width + 0.05
        assert y.min() >= -0.05
        assert y.max() <= BOX_HEIGHT + 0.05


def test_speeds_follow_maxwell_boltzmann(gas: IdealGasSimulation) -> None:
    """Collisions must produce the distribution, not just preserve the mean.

    Started from a Maxwell-Boltzmann draw the distribution should stay put, so
    this checks the shape against the 2D prediction: the most probable speed of
    a 2D gas is sqrt(k_B T / m), not the 3D sqrt(2 k_B T / m).
    """
    gas.apply_controls({"particle_count": 300, "temperature": 500.0, "collisions": True})
    settle(gas, 100.0)

    histogram = gas.snapshot()["histogram"]
    counts = np.array(histogram["counts"])
    theory = np.array(histogram["theory"])
    centres = 0.5 * (np.array(histogram["edges"][:-1]) + np.array(histogram["edges"][1:]))

    measured_peak = centres[int(counts.argmax())]
    predicted_peak = centres[int(theory.argmax())]
    assert measured_peak == pytest.approx(predicted_peak, rel=0.35)


def test_controls_ignore_unknown_and_out_of_range_values(gas: IdealGasSimulation) -> None:
    """A stale browser tab must not be able to destabilise the integrator."""
    gas.apply_controls(
        {"nonsense": 1, "temperature": 1e9, "box_width": -50.0, "particle_count": 100000}
    )
    settle(gas, 10.0)

    snapshot = gas.snapshot()
    assert 6.0 <= snapshot["box"]["width"] <= 26.0
    assert len(snapshot["particles"]["x"]) <= 300
    assert math.isfinite(gas.temperature())
