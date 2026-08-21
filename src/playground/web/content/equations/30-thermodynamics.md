---
title: Thermodynamics and Statistical Mechanics
topics: [thermodynamics, statistical mechanics, transport]
---

### The ideal gas

- $PV = Nk_BT$ — with $N$ the number of *particles* and $k_B$ Boltzmann's constant.
- $PV = nRT$ — the same law with $n$ moles and $R = N_A k_B$.
- $P = \frac{N}{V}k_BT$ — the form to reach for when density is what changed.
- $\rho = \frac{PM}{RT}$ — mass density of an ideal gas.

### Kinetic theory

- $P = \frac{1}{3}\frac{N}{V}m\langle v^2\rangle$ — pressure as momentum flux, in three dimensions.
- $\langle E_k \rangle = \frac{3}{2}k_BT$ — mean kinetic energy per particle in 3D.
- $\langle E_k \rangle = \frac{f}{2}k_BT$ — equipartition: $\frac{1}{2}k_BT$ per degree of freedom.
- $v_{\text{rms}} = \sqrt{\frac{3k_BT}{m}}$ — in 3D; $\sqrt{\frac{2k_BT}{m}}$ in 2D.
- $f(v) = 4\pi\left(\frac{m}{2\pi k_BT}\right)^{3/2} v^2 e^{-mv^2/2k_BT}$ — Maxwell-Boltzmann speed distribution in 3D.
- $f(v) = \frac{mv}{k_BT}e^{-mv^2/2k_BT}$ — the same in 2D, which is what the ideal gas demo draws.
- $\lambda = \frac{1}{\sqrt{2}\,n\sigma}$ — mean free path, with $n$ the number density and $\sigma$ the collision cross-section.
- $p \propto e^{-E/k_BT}$ — the Boltzmann factor: the single most useful line in this section.

### The laws

- $\Delta U = Q - W$ — first law. $W$ is work done *by* the gas; watch the sign convention.
- $W = \int P \, dV$ — work done by an expanding gas; the area under the curve on a $PV$ diagram.
- $dS = \frac{\delta Q_{\text{rev}}}{T}$ — entropy change, along a reversible path.
- $S = k_B\ln\Omega$ — Boltzmann's definition, and the reason entropy is about counting.
- $\Delta S_{\text{universe}} \geq 0$ — second law.

### Processes

- $W = Nk_BT\ln\frac{V_2}{V_1}$ — isothermal work; $\Delta U = 0$, so $Q = W$.
- $PV^\gamma = \text{constant}$ — adiabatic; $Q = 0$, so the gas heats when compressed.
- $TV^{\gamma - 1} = \text{constant}$ — the same process in $T$ and $V$.
- $\gamma = \frac{f + 2}{f}$ — so $\frac{5}{3}$ for a monatomic 3D gas, and $2$ in two dimensions.
- Isobaric: $W = P\Delta V$. Isochoric: $W = 0$, so $\Delta U = Q$.

### Heat

- $Q = mc\Delta T$ — specific heat.
- $Q = mL$ — latent heat, at constant temperature.
- $C_V = \frac{f}{2}Nk_B$, $\quad C_P - C_V = Nk_B$ — heat capacities of an ideal gas.
- $\frac{dQ}{dt} = -\kappa A \frac{dT}{dx}$ — Fourier's law of conduction.
- $P = \sigma A e T^4$ — Stefan-Boltzmann radiation.

### Engines

- $\eta = \frac{W}{Q_h} = 1 - \frac{Q_c}{Q_h}$ — thermal efficiency.
- $\eta_{\text{Carnot}} = 1 - \frac{T_c}{T_h}$ — the ceiling no engine beats.
- $\text{COP} = \frac{T_c}{T_h - T_c}$ — refrigerator coefficient of performance.

### Real gases and transport

- $\left(P + \frac{an^2}{V^2}\right)(V - nb) = nRT$ — van der Waals: $a$ for attraction, $b$ for the space molecules occupy.
- $\frac{PV}{Nk_BT} = 1 + B_2(T)\frac{N}{V} + \ldots$ — the virial expansion; the ideal gas law is its first term.
- $\langle x^2 \rangle = 2Dt$ — diffusion in one dimension; $2dDt$ in $d$ dimensions.
- $D = \frac{k_BT}{6\pi\eta r}$ — Stokes-Einstein relation for a sphere in a fluid.
