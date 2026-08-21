---
title: The Ideal Gas
summary: Pressure, temperature and density of a gas, measured from the atoms up.
---

## What you are looking at

A box of atoms. Nothing more. Each one flies in a straight line until it hits a
wall or another atom, and every collision is perfectly elastic. There is no
temperature written anywhere in the program, and no pressure either — both of
the numbers in the panel are *worked out from the atoms*, which is the whole
point.

Watch the two large numbers under the box. On the left is $P \cdot V$, computed
from the momentum the atoms actually deliver to the walls. On the right is
$N k_B T$, computed from how fast they happen to be moving. They agree, and they
keep agreeing while you turn every knob on the page. That agreement is the ideal
gas law:

$$ PV = N k_B T $$

Nobody enforces it. It falls out.

## Where each quantity comes from

### Temperature is average kinetic energy

Temperature is not a substance the box contains. It is a statement about the
average kinetic energy of the atoms in it. In two dimensions each atom has two
degrees of freedom, and equipartition gives $\frac{1}{2}k_B T$ to each:

$$ \langle E_k \rangle = \tfrac{1}{2} m \langle v^2 \rangle = k_B T $$

so the simulation measures the temperature by averaging $v^2$ over every atom:

$$ T = \frac{m \langle v^2 \rangle}{2 k_B} $$

!!! note "Why 2 and not 3"
    In three dimensions you would have met $\langle E_k \rangle = \frac{3}{2}k_B T$.
    The 3 is the number of directions an atom can move in, not a law of nature.
    This box is flat, so it is a 2. Whenever a factor like that appears, ask what
    it is counting.

### Pressure is momentum delivered to the walls

Every time an atom bounces off a wall, the wall reverses the component of its
momentum perpendicular to it, and receives $2m|v_\perp|$ in return. Pressure is
that momentum transfer, per unit area, per unit time:

$$ P = \frac{1}{A\,\Delta t} \sum_{\text{hits}} 2 m |v_\perp| $$

The simulation adds up exactly that sum, over a short window, and reports it.
Nothing about $N$, $V$ or $T$ enters the calculation. That is why the agreement
with $Nk_BT/V$ is worth something: the two sides of the equation are computed by
completely different routes.

The pressure readout flickers a little. It should: pressure is an *average* over
a finite number of impacts, and with a few hundred atoms the fluctuations are
genuinely visible. Turn $N$ down to twenty and watch the number become unusable.
That is a real result — thermodynamic quantities are only sharp because $N$ is
normally astronomical.

### Density is what you are actually changing

The piston knob does not change the pressure. It changes the volume. The
pressure changes *because* the same atoms now hit the same walls more often in a
smaller box. Every knob on the panel works like this: you change something
mechanical, and the thermodynamics follows.

## The knobs, and what each one tests

| Knob | What it changes physically | What to watch |
|---|---|---|
| Container width | Moves the piston, changing $V$ | $P$ rises as $V$ falls; $PV$ stays put if the thermostat is on |
| Number of atoms | $N$ | $P$ scales with $N$ at fixed $V$ and $T$ |
| Temperature | Rescales all speeds towards the target | Atoms visibly speed up; the histogram widens and shifts right |
| Gas | The atomic mass $m$ | Heavier atoms move *slower* at the same $T$ — and give the same $P$ |
| Thermostat | Whether the walls conduct heat | Off: compressing the gas heats it |
| Atom–atom collisions | Whether atoms see each other at all | Almost nothing happens to $P$. See below. |

## Two things worth being surprised by

**The gas does not care which gas it is.** Switch from helium to krypton, twenty
times heavier. The atoms slow down dramatically — and the pressure does not move.
At fixed temperature, heavier atoms carry the same average kinetic energy, and
pressure only ever knew about energy. This is why the ideal gas law has no term
for what the gas is made of.

**Collisions barely matter — until they do.** Switch off atom–atom collisions
and the atoms pass straight through each other, which is what the textbook ideal
gas actually assumes. At a fixed volume the pressure does not move. Collisions
redistribute energy between atoms, but they do not create or destroy it, and the
walls only ever see the total.

Now compress the box with collisions still off, and watch the measured pressure
climb *above* the prediction and stay there. The piston only ever pushes along
$x$, so it only ever speeds atoms up along $x$ — and with no collisions there is
nothing to share that energy out over the other direction. The gas ends up
pushing harder sideways than vertically, and

$$ \langle v_x^2 \rangle \neq \langle v_y^2 \rangle $$

which means it is not in equilibrium, and $PV = Nk_BT$ is a statement about
gases in equilibrium. Turn collisions back on and the excess drains away within
a few hundred picoseconds as the atoms share the energy back out.

That is the most useful thing on this page. The ideal gas law does not merely
assume non-interacting particles; it assumes particles that interact *just
enough* to stay in equilibrium and then not at all. Both halves of that
sentence are doing work.

!!! exercise "Try this: predict, then check"
    1. Set the thermostat **on**, note $P$, then halve the container width.
       Predict $P$ before you let go of the slider. (Halving $V$ at fixed $T$
       and $N$ should double $P$.)
    2. Now switch the thermostat **off** and compress again. $P$ more than
       doubles. Where did the extra energy come from? Watch the temperature
       readout while the piston moves, not after.
    3. Double $N$ at fixed $T$ and $V$. Does $P$ double? Does the temperature
       change? Should it?
    4. Set $N$ to 300 and note how steady the pressure reading is. Drop to
       $N = 10$. Estimate how the size of the fluctuation compares with
       $1/\sqrt{N}$.
    5. Switch to helium, then krypton, at the same temperature. Predict the
       ratio of their r.m.s. speeds from $v_{\text{rms}} = \sqrt{2k_BT/m}$ and
       check it against the readout.
    6. Switch collisions **off**, compress hard, and watch the measured pressure
       sit stubbornly above the prediction. Explain the gap before switching
       collisions back on — then time how long the gap takes to close.

## Where this model stops being honest

It is two-dimensional; the box is a flat tray, so "volume" is an area, and the
familiar $\frac{3}{2}k_BT$ is a $k_BT$. Real atoms are not hard disks, and at
high density they attract each other — which is what the van der Waals equation
exists to repair, and what the compression knob will *never* show you here.
Quoting the pressure in megapascals also requires attributing a depth to a flat
box; the write-up in the [instructor notes](notes) says exactly what was assumed.

None of that stops $PV = Nk_BT$ from emerging out of nothing but atoms, walls
and arithmetic, which is the thing worth taking away.
