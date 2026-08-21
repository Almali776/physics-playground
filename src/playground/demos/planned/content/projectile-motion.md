---
title: Projectile Motion, With and Without Air
---

## The idea

Launch a projectile and draw two trajectories at once: the ideal parabola from
the first week of mechanics, and the path a real object takes when the air
pushes back. The gap between them is the lesson.

Without drag the motion separates cleanly:

$$ x(t) = v_0 t \cos\theta, \qquad y(t) = v_0 t \sin\theta - \tfrac{1}{2} g t^2 $$

and the range is maximised at exactly $45°$. With quadratic drag,
$\vec{F}_d = -\tfrac{1}{2} \rho C_d A |\vec{v}| \vec{v}$, none of that survives:
the two axes couple, there is no closed form, the trajectory becomes asymmetric,
and the optimal launch angle drops well below $45°$.

## Planned controls

Launch speed, launch angle, mass, drag coefficient (including zero), and a
choice of projectile — ping-pong ball, baseball, cannonball — chosen so that the
mass-to-area ratio does something visible.

## What a student should come away with

* That $45°$ is a result about *vacuum*, not about throwing.
* That "negligible air resistance" is a claim with a size, which can be checked.
* That coupling two equations is what makes a problem need a computer.

!!! note "Not built yet"
    This page is the specification. Building it means adding one package under
    `src/playground/demos/` — see [How this works](/about).
