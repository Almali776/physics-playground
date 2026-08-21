# Adding a demo

Roughly an hour's work, most of it physics. Nothing outside your own directory
needs to change.

## 1. Copy the template

```bash
cp -r src/playground/demos/_template src/playground/demos/my_demo
```

Use a Python-legal directory name (underscores) and a URL-legal slug (hyphens).
The ideal gas demo is `demos/ideal_gas/` with slug `ideal-gas`.

## 2. Write the physics

`simulation.py` subclasses `Simulation` and implements three methods:

```python
class MySimulation(Simulation):
    def apply_controls(self, values: dict) -> None:
        """A knob moved. Called with only what changed."""

    def advance(self, elapsed: float) -> None:
        """Advance by `elapsed` seconds of wall-clock time."""

    def snapshot(self) -> dict:
        """One frame, JSON-serialisable. Put your readout values under
        the key "readouts"; everything else is yours to shape."""
```

Two rules, both load-bearing:

* **No web imports in this file.** If you find yourself wanting `fastapi` here,
  something has gone wrong. Keeping physics web-free is what makes it testable
  and readable.
* **`apply_controls` must survive nonsense.** Clamp everything. A stale browser
  tab can send any value at all, and an integrator handed a bad number will
  produce NaNs for the rest of the session.

On sub-stepping: `advance` receives one frame's worth of wall-clock time
(≈ 1/30 s). A stable integrator usually needs a much smaller step, so loop
internally, and cap the number of sub-steps so a slow client degrades into slow
motion rather than into an unresponsive server.

## 3. Declare the demo

`demo.py` subclasses `SimulationDemo`: metadata, a tuple of `Control`s, a tuple
of `Readout`s, and `build_simulation()`. The whole user interface is generated
from this — there is no HTML to write.

```python
Control(key="temperature", label="Temperature", kind="slider",
        minimum=20, maximum=1200, step=10, default=300, unit="K",
        group="The gas", help="Raise it and the atoms simply move faster.")
```

`key` is what arrives in `apply_controls`. `kind` is `slider`, `toggle` or
`select` (with `options=[{"value": ..., "label": ...}]`). Controls sharing a
`group` are boxed together, in the order they first appear.

```python
Readout(key="pressure_measured", label="Pressure, measured",
        unit="MPa", digits=3, origin="measured")
```

`key` must match a key in `snapshot()["readouts"]`. `origin` is `measured`,
`predicted` or `setting`, and it is colour-coded on the page.

!!! Use `measured` and `predicted` together wherever you can.
    Showing a quantity computed two independent ways, and letting the student
    watch them agree, is the single most useful thing these demos do.

`topics` on the demo does double duty: it labels the card on the index page
*and* decides which sections of the equation sheet open when a student is on
your page. Use the same words the sheet uses — `mechanics`, `kinematics`,
`gravitation`, `oscillations`, `waves`, `optics`, `thermodynamics`,
`statistical mechanics`, `transport`, `electromagnetism`, `relativity`,
`quantum mechanics` — or add a matching `topics:` entry to a section in
`web/content/equations/`.

Finally, export it — this is the only name the registry looks for:

```python
DEMO = MyDemo()
```

## 4. Draw it

Rename `static/template.js` to `static/<your-slug>.js`. It exports one function:

```js
export function createRenderer({ canvas, extra, spec }) {
  return {
    onFrame(data, meta) { /* draw data - it is your snapshot() */ },
    onResize() {},
  };
}
```

`canvas` is the main stage, already sized for the display's pixel ratio; scale
your drawing by `window.devicePixelRatio`. `extra` is an empty `<div>` under the
canvas for any extra panels — the ideal gas demo puts its live equation and its
histogram there. An optional `static/<your-slug>.css` is loaded automatically.

The generic front end already handles the socket, the panel, the readouts, the
pause and reset buttons, and dropping stale frames. Your module only paints.

## 5. Write the explanation

`content/explanation.md`, in Markdown, with `$maths$` and `$$display maths$$`
compiled to MathML on the server. `!!! note` and `!!! exercise` blocks are
styled. `content/notes.md` is optional and gets its own page linked from the
demo.

Every explanation should end with a section — "Where this model breaks down" —
giving the assumptions, the range over which they hold, and which control takes
the model outside it. Describe a model in terms of validity, not virtue: it is
accurate or applicable over a domain, and breaks down beyond it. A write-up that
never states the limits of its model teaches the wrong lesson about simulations.

## 6. Test the physics

Add `tests/test_my_demo.py`. Drive the simulation directly — no web server, no
browser:

```python
def test_the_thing_it_claims(gas):
    sim = MySimulation()
    sim.apply_controls({"temperature": 300})
    run_for(sim, 50.0)
    assert sim.something() == pytest.approx(expected, rel=0.1)
```

`run_for` lives in `tests/conftest.py`. Test the *claim the demo makes on
screen*: if the page says the measured pressure matches `NkT/V`, that is the
assertion to write.

## 7. Run it

```bash
make up
```

The bind mount and `--reload` pick up new files, so there is nothing to rebuild.
`make urls` will list your demo; `make test` runs your test.

## Removing a planned demo from the roadmap

The nine unbuilt demos live in `demos/planned/`, generated from the `ROADMAP`
tuple in its `__init__.py` plus one Markdown file each. When you build one:
delete its tuple entry and move `planned/content/<slug>.md` into your new demo's
`content/explanation.md`. The index page updates itself.
