---
title: Orbits and Kepler's Laws
---

## The idea

Place a satellite, give it a sideways velocity, and let Newtonian gravity do the
rest. Vary the launch speed and the conic sections appear in order: an ellipse,
a circle at exactly the right speed, an ellipse the other way, then a parabola
and a hyperbola at escape velocity.

$$ \vec{F} = -\frac{GMm}{r^2}\hat{r} $$

The demo should shade the area swept by the radius vector so that Kepler's
second law — equal areas in equal times — is something you *see* rather than
something you are told, and it should plot $T^2$ against $a^3$ as the student
collects orbits.

## Planned controls

Launch speed and direction, central mass, and a toggle between a symplectic
integrator and naive Euler — because watching an orbit spiral into the sun
through nothing but accumulated numerical error is the best possible argument
for caring about integrators.

## What a student should come away with

* That an orbit is a fall that keeps missing.
* That angular momentum conservation *is* Kepler's second law.
* That a plausible-looking numerical method can quietly destroy a conserved
  quantity.

!!! note "Not built yet"
    This page is the specification.
