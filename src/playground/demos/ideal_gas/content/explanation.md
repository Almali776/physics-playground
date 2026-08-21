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
| Atom size | How much room the atoms take up | Nothing, until they get big. Then $PV$ leaves $Nk_BT$. |
| Thermostat | Whether the walls conduct heat | Off: compressing the gas heats it |
| Atom–atom collisions | Whether atoms see each other at all | Almost nothing happens to $P$. See below. |

## Squeezing the box at constant temperature

With the thermostat on, compressing the gas is an *isothermal* process: the
walls carry away exactly the heat the piston puts in, and $T$ stays where you
set it. Watch the temperature readout while you drag the piston — it does not
move. That means

$$ PV = Nk_BT = \text{constant} $$

so as $V$ falls, $P$ rises in exact proportion, and the product does not budge.
Both large numbers under the box should sit on top of each other from one end of
the slider to the other. Boyle's law is not a separate fact to memorise; it is
the ideal gas law with two of its four symbols held still.

Switch the thermostat **off** and the same compression becomes *adiabatic*: no
heat leaves, the piston's work has nowhere to go but the atoms, and $T$ climbs.
Now $PV$ rises — because $Nk_BT$ rose with it. The two sides still agree. They
always agree; what changes is whether $T$ was allowed to move.

## When the ideal gas law stops working

Drag **atom size** up to 0.19 nm — argon's real van der Waals radius — and watch
what happens to the ratio under the box. It leaves 1.00, and it gets worse the
harder you squeeze. Nothing about $N$, $V$ or $T$ has changed. The ideal gas law
is simply no longer true, for a reason worth knowing:

**An ideal gas is one whose particles occupy no space.** Real ones do. A disk of
radius $r$ denies its neighbours the area around it, so the gas has less room
than the box suggests, and the pressure is higher than $Nk_BT/V$ by a factor
that grows with the fraction $\phi$ of the box the atoms cover:

$$ \frac{PV}{Nk_BT} = 1 + 2\phi + \ldots $$

That is the two-dimensional ancestor of the $b$ in van der Waals' equation,

$$ \left(P + \frac{an^2}{V^2}\right)(V - nb) = nRT $$

where $b$ subtracts the space the molecules take up. (These atoms have no
attraction, so nothing here produces the $a$ term.)

The "box covered by atoms" readout is the whole story in one number. At the
default it reads well under 1% and the ideal prediction is right to within the
noise. Push it past a few per cent and the ideal prediction visibly fails —
while the **hard-disk prediction**, which knows about $\phi$, keeps tracking the
measurement to better than a per cent. Two predictions, one measurement, and you
can see exactly which assumption broke.

!!! note "The last per cent: a small box has a lot of wall"
    Even with the atoms shrunk, a residual of a percent or two survives, and it
    is not a bug. An atom's *centre* cannot approach a wall closer than its own
    radius, so the space available to the gas is slightly smaller than the box
    it is measured against. That correction scales as $r/L$ — the ratio of an
    atom to the box — so in a real container it is around $10^{-8}$ and utterly
    invisible. Here the box is about a hundred atoms wide, which is the price of
    being able to see individual atoms at all.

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
    7. Note the ratio, then drag **atom size** from 0.06 to 0.19 nm with
       everything else fixed. Predict from $1 + 2\phi$ what the ratio should
       become, using the "box covered by atoms" readout for $\phi$, and check
       it. Then compress and watch the disagreement grow.

## Where this model breaks down

It is two-dimensional; the box is a flat tray, so "volume" is an area, and the
familiar $\frac{3}{2}k_BT$ is a $k_BT$. Real atoms are not hard disks: they
attract each other at a distance, which is what the $a$ term in van der Waals'
equation exists to repair and what this model will *never* show you, at any
setting. The atoms are also drawn smaller than argon really is, because a box
small enough to show you individual atoms is too small to hold real ones without
their size mattering — that trade-off is now a slider rather than a secret.
Quoting the pressure in megapascals also requires attributing a depth to a flat
box; the write-up in the [instructor notes](notes) says exactly what was assumed.

None of that stops $PV = Nk_BT$ from emerging out of nothing but atoms, walls
and arithmetic, which is the thing worth taking away.
