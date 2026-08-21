---
title: Ideal gas — instructor notes
---

# Ideal gas: instructor notes

## Learning objectives

After working with this demo a student should be able to:

1. State that temperature *is* mean kinetic energy per degree of freedom, and
   compute $T$ from $\langle v^2 \rangle$.
2. Derive pressure as momentum flux to a wall, rather than quote it as a
   primitive quantity.
3. Predict the effect on $P$ of changing $V$, $N$, $T$ and $m$ separately, and
   say which of those the ideal gas law is *insensitive* to.
4. Distinguish an isothermal from an adiabatic compression by what happens to
   $T$ while the piston moves.
5. Explain why thermodynamic quantities are sharp for large $N$ and noisy for
   small $N$.

## Common misconceptions this demo is aimed at

**"Pressure is a force the gas has."** Students frequently treat pressure as a
stored property. Here it is visibly a *rate*: stop the atoms (pause) and the
pressure reading has no meaning at all. Ask what the pressure of a single atom
is; the question does not have an answer until you say "averaged over how long".

**"Heating a gas adds pressure directly."** The chain is: heating raises speeds,
faster atoms hit the walls harder and more often, that is the pressure. Making
students walk that chain out loud before touching the temperature slider is
worth more than the slider is.

**"Heavier gas, more pressure."** Very common, and cleanly refuted by switching
helium to krypton at fixed $T$. Momentum per impact goes up as $m$; impact rate
goes down as $1/\sqrt{m}$ through the speed; the two effects cancel exactly,
because pressure only knows about $mv^2$.

**"Ideal means non-interacting, full stop."** The collisions toggle is the
sharpest tool on the page. At fixed volume, switching collisions off changes
nothing measurable — which supports the naive reading. Compressing with them off
then breaks the law visibly, because the piston pumps energy into $x$ alone and
nothing redistributes it. The measured pressure settles perhaps 20–40% above
$Nk_BT/V$ and stays there. Students who can explain that gap understand what
"in equilibrium" is doing in the statement of the law, and most textbooks never
give them a chance to find out.

**"The ideal gas law is a law of nature."** It is a limit. The demo can be pushed
towards the regime where the assumption fails — high $N$, minimum width, krypton
— and while this model still obeys $PV = Nk_BT$ (its atoms have no attraction),
the students can be asked what a real gas would do differently and why van der
Waals wrote down two correction terms rather than one.

## What the model does, precisely

* Two-dimensional hard disks, elastic disk–disk and disk–wall collisions.
* Velocity Verlet is unnecessary here: there are no forces between collisions,
  so positions advance ballistically with a fixed step of 0.02 ps.
* Collision detection is exhaustive $O(N^2)$ pair testing per step. With
  $N \le 300$ this is under a millisecond in NumPy and the code stays readable;
  a spatial hash would be faster and much harder to trust.
* The thermostat is Berendsen velocity rescaling with $\tau = 0.8$ ps, clamped
  to a 10% change per step. It is *not* a canonical thermostat: it does not
  produce correct energy fluctuations. That does not matter for the mean
  quantities shown here, but say so if a student asks what the thermostat is
  doing to the statistics.
* The piston moves at a finite 0.25 nm/ps, comparable with thermal speeds. This
  is deliberate: it makes the work done on the gas visible as heating with the
  thermostat off. It also means fast compressions are *not* quasi-static, and a
  keen student may notice the gas near the piston is briefly hotter than the gas
  far from it. That is real physics, not a bug.

## Assumptions behind the displayed units

Simulation units are molecular: nanometres, picoseconds, unified mass units, so
$k_B = 8.3145 \times 10^{-3}\ \mathrm{u\,nm^2\,ps^{-2}\,K^{-1}}$.

A two-dimensional gas exerts force per unit *length*, whose SI unit is N/m, not
Pa. To quote a number a student can compare with a bicycle pump, the box is
given a nominal depth of 1 nm, so that

$$ 1\ \mathrm{u\,nm^{-1}\,ps^{-2}} = 1.66 \times 10^{6}\ \mathrm{Pa} = 1.66\ \mathrm{MPa}. $$

The megapascals on screen are therefore a *convention*, and worth flagging in
class. Everything internal to the simulation, and the $PV = Nk_BT$ comparison
itself, is done in the 2D units where the identity is exact.

Typical numbers: 120 argon atoms in a $20 \times 16$ nm box at 300 K give a
number density around $0.4\ \mathrm{nm^{-2}}$, which is a *dense* gas — roughly
what you would find at hundreds of atmospheres. The box was sized for visibility,
not for realism. Students who compute a mean free path will find it comparable
to the box, and should be encouraged to notice that.

## Suggested 15-minute sequence

1. Ask for a prediction before the page is opened: what happens to $P$ if the
   box is halved? (Most will say "doubles"; ask *why*, and insist on atoms.)
2. Open the demo, thermostat on, run the compression, check the prediction.
3. Repeat with the thermostat off. Ask where the extra energy came from before
   revealing that the piston did work.
4. Switch gases at fixed $T$. Collect predictions first; the cancellation is the
   memorable moment of the session.
5. Drop $N$ to 10 and let them watch thermodynamics stop working.

## Extensions worth assigning

* Have students verify $P \propto 1/V$ by recording six points and plotting
  $P$ against $1/V$ — the readouts are stable enough for a real graph.
* Ask for the ratio $\gamma$ from an adiabatic compression: in 2D, $PV^\gamma$
  is constant with $\gamma = 2$ for a monatomic gas. The demo can be pushed to
  test this, and it is a genuinely non-obvious prediction.
* Ask what would have to change in `simulation.py` to make the gas
  three-dimensional, and which factor of 2 becomes a 3. The answer is short,
  which is the pedagogical point.
