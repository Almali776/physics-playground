---
title: Constants and Units
topics: []
---

### Fundamental constants

| Symbol | Value | Name |
|---|---|---|
| $c$ | $2.998 \times 10^8$ m/s | speed of light in vacuum |
| $h$ | $6.626 \times 10^{-34}$ J s | Planck constant |
| $\hbar$ | $1.055 \times 10^{-34}$ J s | reduced Planck constant |
| $k_B$ | $1.381 \times 10^{-23}$ J/K | Boltzmann constant |
| $N_A$ | $6.022 \times 10^{23}$ /mol | Avogadro constant |
| $R$ | $8.314$ J/(mol K) | gas constant, $= N_A k_B$ |
| $e$ | $1.602 \times 10^{-19}$ C | elementary charge |
| $G$ | $6.674 \times 10^{-11}$ N m²/kg² | gravitational constant |
| $\varepsilon_0$ | $8.854 \times 10^{-12}$ F/m | permittivity of free space |
| $\mu_0$ | $1.257 \times 10^{-6}$ T m/A | permeability of free space |
| $\sigma$ | $5.670 \times 10^{-8}$ W/(m² K⁴) | Stefan-Boltzmann constant |

### Masses

| Symbol | Value | Name |
|---|---|---|
| $m_e$ | $9.109 \times 10^{-31}$ kg | electron |
| $m_p$ | $1.673 \times 10^{-27}$ kg | proton |
| $u$ | $1.661 \times 10^{-27}$ kg | unified atomic mass unit |

### Handy numbers

- $g = 9.81$ m/s² — standard gravity.
- $1\ \text{eV} = 1.602 \times 10^{-19}$ J.
- $k_BT = 25.7$ meV at 298 K — room temperature, in the units atoms care about.
- $1$ atm $= 1.013 \times 10^5$ Pa. $1$ bar $= 10^5$ Pa.
- $1$ Å $= 10^{-10}$ m $= 0.1$ nm.
- $22.4$ L — volume of one mole of ideal gas at 0 °C and 1 atm.

### The units this site simulates in

Atoms are awkward in SI, so the demos work in molecular units and convert only
at the readouts. This is the same system GROMACS and most molecular dynamics
codes use.

| Quantity | Unit | In SI |
|---|---|---|
| length | nm | $10^{-9}$ m |
| time | ps | $10^{-12}$ s |
| mass | u | $1.661 \times 10^{-27}$ kg |
| velocity | nm/ps | $10^{3}$ m/s |
| energy | u nm²/ps² | $1.661 \times 10^{-21}$ J = 1.661 zJ |

In these units $k_B = 8.314 \times 10^{-3}$ u nm² ps⁻² K⁻¹ — the same digits as
the gas constant, which is not a coincidence.
