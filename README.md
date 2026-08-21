# Physics Playground

Small, interactive demonstrations of physical concepts for undergraduates.
A Python backend does the physics; the browser only draws.

The first demo is **the ideal gas**: a box of atoms whose pressure and
temperature are *measured from the atoms* and shown next to what
$PV = Nk_BT$ predicts, so a student can watch the two agree while turning every
knob on the page.

---

## Running it

Everything this project needs is installed inside a Docker image. **Nothing is
installed on your machine.** The only thing you need is Docker with the Compose
plugin; the only entry point is the Makefile.

```bash
make build     # build (or rebuild) the image
make up        # start the server:  http://localhost:8000
make down      # stop and remove the container
```

Other targets:

```bash
make logs      # follow the server log
make test      # run the physics and web tests inside the container
make shell     # a shell inside the running container
make urls      # list every demo the server exposes
make clean     # remove the container and the image
make help      # all of the above
make up PORT=8080   # any target takes PORT
```

`src/` is bind-mounted into the container, so editing Python restarts the server
automatically. You only need `make build` again when `requirements.txt` or the
Dockerfile changes.

---

## Layout

```
Makefile                  the single entry point
docker/                   everything about the environment, and nothing else
  Dockerfile              the image
  compose.yaml            the dev container and its bind mounts
  requirements.txt        installed into the image, never onto the host
src/playground/
  core/                   the framework: Demo, Control, Readout, Simulation, units
  registry.py             discovers demos automatically - no list to maintain
  web/                    FastAPI app, templates, Markdown->HTML, WebSocket loop
    content/              site-level prose (index, about)
      equations/          the equation sheet: one Markdown file per section
    static/               shared CSS and vanilla-JS modules; no build step
    templates/            Jinja2 templates; generic, never demo-specific
  demos/
    ideal_gas/            physics + prose + drawing code, one self-contained folder
    planned/              the roadmap: nine specified, not-yet-built demos
    _template/            copy this to start a new demo
tests/                    physics tested as physics, plus the web layer
docs/                     architecture and the guide to adding a demo
```

### The rule that keeps it clean

**Imports flow one way.** `web` may import `core`; `core` imports nothing of
ours; a demo imports `core` and nothing else. No demo knows another demo exists,
and no part of the web layer knows the name of any demo. Demo number ten cannot
make a mess of demo number one, because there is nowhere for them to meet.

Consequently, a demo is *one directory*:

```
demos/my_demo/
  __init__.py         exports DEMO
  demo.py             metadata, the knobs, the readouts
  simulation.py       the physics - no web imports allowed
  content/
    explanation.md    the student-facing write-up (Markdown, with $maths$)
    notes.md          optional instructor notes
  static/
    my-demo.js        draws the snapshots
    my-demo.css       optional
```

Drop it in and it appears on the front page. There is no route to register, no
list to edit and no build step to run. See `docs/ADDING_A_DEMO.md`.

---

## How a demo runs

1. The page is generated from what the demo declares about itself — every
   slider, every readout. No demo writes HTML.
2. The browser opens a WebSocket; the server builds one simulation **per
   connection**, so no state is shared between students.
3. Thirty times a second the server advances the physics in NumPy and sends a
   snapshot; the browser draws it.
4. Moving a knob sends one small JSON message back. Nothing reloads.

## The equation sheet

Every page carries a slide-out reference sheet (the tab on the right, or press
<kbd>E</kbd>; <kbd>Esc</kbd> closes it, and the box at the top filters it).
Eight sections — mechanics, oscillations and waves, thermodynamics,
electromagnetism, relativity, quantum, constants and units, and the mathematics
that keeps coming up — around 320 equations in all.

It opens on whatever is relevant: each section declares its topics in front
matter, each demo already declares its own, and the matching sections are opened
and flagged "on topic". No demo had to be changed for that to work.

Sections are Markdown files in `src/playground/web/content/equations/`,
discovered like demos are: `30-thermodynamics.md` becomes section `thermodynamics`
at position 30. Adding a section is adding a file. `/equations` serves the whole
sheet as a page, laid out to print.

## Documentation

All explanatory text is Markdown, compiled to HTML when the page is requested —
so fixing a sentence needs no build and no restart, and prose stays reviewable
as prose. Equations are written as `$...$` and rendered to **MathML on the
server**: no MathJax, no KaTeX, no web fonts, and they still render with
JavaScript disabled.

## Credentials and data

There are none, by design. No accounts, no database, no API keys, no large data
files — demos generate their data at runtime. If a credential is ever needed it
belongs in an environment variable read in `src/playground/config.py`, with
`.env` staying untracked; `.gitignore` is already set up for that.

## Tests

```bash
make test
```

The physics tests drive the simulations directly with no web server involved —
possible only because the physics has no idea the web exists. They check that
the measured pressure obeys $PV = Nk_BT$, that Boyle's law holds, that adiabatic
compression heats the gas while isothermal compression does not, that energy is
conserved, and that no atom ever escapes the box.
