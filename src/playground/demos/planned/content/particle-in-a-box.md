---
title: A Particle in a Box
---

## The idea

The quantum counterpart of the ideal gas demo, and a deliberate echo of it: one
particle, one box, and the question of what it is allowed to do.

Confine a particle to a box of width $L$ with impenetrable walls and only certain
wavefunctions fit:

$$ \psi_n(x) = \sqrt{\frac{2}{L}}\sin\frac{n\pi x}{L}, \qquad
   E_n = \frac{n^2\pi^2\hbar^2}{2mL^2} $$

Quantisation appears for the same reason a guitar string has harmonics — the ends
are held down. That analogy is the point of the demo, so the string and the
wavefunction should be drawn with the same code.

## Planned controls

Box width, quantum number $n$, particle mass, and a superposition builder that
mixes two states and animates $|\psi|^2$ sloshing — the clearest demonstration
that a stationary state is stationary and a superposition is not.

## What a student should come away with

* That quantisation comes from boundary conditions, not from mystery.
* That $E_n \propto 1/L^2$, so confinement costs energy — which is why matter
  resists compression.
* That $|\psi|^2$ is what is observable, and its phase is what makes it move.

!!! note "Not built yet"
    This page is the specification.
