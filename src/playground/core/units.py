"""The unit system shared by the demos.

Simulating atoms in SI units means multiplying numbers around 1e-27 by numbers
around 1e-13, which is both numerically awkward and impossible to read. We use
the standard *molecular dynamics* unit system instead (the one GROMACS uses):

======================  ===================  ==================================
quantity                unit                 in SI
======================  ===================  ==================================
length                  nanometre (nm)       1e-9 m
time                    picosecond (ps)      1e-12 s
mass                    unified mass (u)     1.660539e-27 kg
velocity                nm/ps                1e3 m/s
energy                  u nm^2/ps^2          1.660539e-21 J
======================  ===================  ==================================

Every number inside a simulation is in these units. Conversion to something a
student recognises (kelvin, m/s, megapascal) happens once, at the readout
boundary, using the constants below - never scattered through the physics.
"""

from __future__ import annotations

from typing import Final

# --- Fundamental constants, expressed in molecular units -------------------

#: Boltzmann's constant in u nm^2 / (ps^2 K).
BOLTZMANN: Final[float] = 8.314462618e-3

#: Unified atomic mass unit, in kilograms.
ATOMIC_MASS_KG: Final[float] = 1.66053906660e-27


# --- Conversions to familiar units -----------------------------------------

#: nm/ps -> m/s
SPEED_TO_M_PER_S: Final[float] = 1.0e3

#: u nm^2/ps^2 -> zeptojoule (1e-21 J), a convenient size for one particle.
ENERGY_TO_ZJ: Final[float] = 1.66053906660

#: A two-dimensional gas exerts a force per unit *length*, not per unit area.
#: To quote a pressure a student can compare with a tyre gauge we attribute a
#: nominal depth to the box; 1 nm is the natural choice in this unit system.
#: The assumption is stated explicitly in the demo's write-up.
NOMINAL_DEPTH_NM: Final[float] = 1.0

#: u/(nm ps^2) -> megapascal.  1 u/(nm ps^2) = 1.66054e6 Pa.
PRESSURE_TO_MPA: Final[float] = 1.66053906660


# --- A few atoms, for demos that let the student pick a gas ----------------

#: name -> (display label, mass in u, hard-sphere radius in nm)
NOBLE_GASES: Final[dict[str, tuple[str, float, float]]] = {
    "he": ("Helium", 4.003, 0.140),
    "ne": ("Neon", 20.180, 0.154),
    "ar": ("Argon", 39.948, 0.188),
    "kr": ("Krypton", 83.798, 0.202),
}
