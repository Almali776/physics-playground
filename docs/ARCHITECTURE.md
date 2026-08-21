# Architecture

This repository is teaching material twice over: once in what the demos show,
and once in how it is put together. This document is the second part.

## The one rule

**Imports flow one way.**

```
        demos/*  ──imports──▶  core
                                 ▲
        web  ──────imports───────┘
        web  ──imports──▶  registry ──discovers──▶ demos/*
```

* `core` imports nothing of ours. It defines what a demo *is*.
* A demo imports `core`, and nothing else in the project. Never `web`, never
  another demo.
* `web` imports `core` and `registry`. It never names a demo.

Everything else about the layout follows from wanting that rule to stay true at
demo number ten. If a change requires breaking it, the change is wrong.

## The three interfaces

### `Demo` — what appears on the site

Metadata plus two declarations: `controls` (the knobs) and `readouts` (the
numbers). The page, the control panel, the readout table and the WebSocket route
are all generated from these. No demo writes HTML or registers a route.

### `Simulation` — the physics

Three methods: `apply_controls`, `advance`, `snapshot`. Pure Python and NumPy,
with no awareness of HTTP. This is the whole reason `tests/test_ideal_gas.py`
can assert that $PV = Nk_BT$ without starting a server.

### The drawing module — `static/<slug>.js`

Exports `createRenderer({canvas, extra, spec})`. Receives snapshots, paints
them, contains no physics. Vanilla ES modules; no bundler, no framework, no
build step, nothing to install.

## Request lifecycle

```
GET /demos/ideal-gas
    registry.get(slug) ──▶ demo.as_dict()   the whole UI spec, as JSON
    documents.load(demo.explanation_path)   Markdown ──▶ HTML (+ MathML)
    templates/demo.html                     generic; embeds the spec

WS  /ws/demos/ideal-gas
    demo.create_simulation()                one instance for this connection
    loop at 30 Hz:
        sim.advance(dt) ; sim.snapshot() ──▶ JSON frame
    on message:
        sim.apply_controls({...})
```

One simulation per connection, created on connect and dropped on disconnect. No
state is shared between students, so two people can use the same demo without
fighting over the piston.

## Deliberate choices

**Physics on the server, drawing in the browser.** The physics is the teaching
material: it should be in one readable language, testable with pytest, and open
to a student who wants to read `simulation.py`. The cost is bandwidth (a few
kilobytes per frame) and that the server does real work per connection. For a
lecture-sized audience this is the right trade; for thousands of concurrent
users it would not be.

**A hard cap on work per frame.** `advance()` receives elapsed wall-clock time,
clamped by `Settings.max_frame_seconds`, and each simulation caps its own
sub-steps. A backgrounded tab, a suspended laptop or an overloaded server
degrades into slow motion, never into a blown-up integrator or a wedged
event loop.

**$O(N^2)$ collision detection.** With $N \le 300$ NumPy does the whole pair
table in well under a millisecond, and a student can read the six lines that do
it. A spatial hash would be faster and much harder to believe. Choose the
readable algorithm until the profile says otherwise.

**Markdown compiled per request.** Cached on file modification time, so repeat
views are free and an edit shows up on reload. Prose lives next to the code it
explains and stays reviewable as prose in a diff.

**MathML, not MathJax or KaTeX.** Equations are converted to MathML on the
server by `web/mathml.py`. No JavaScript library, no web fonts, no CDN, and the
maths renders with scripting disabled. The extension registers at preprocessor
priority 28 — below `normalize_whitespace`, which strips the markers that
protect stashed HTML, and above `fenced_code`, so that maths inside code blocks
stays code. That number is load-bearing; there is a test for it.

**The equation sheet is discovered, not wired.** `web/equations.py` reads
`web/content/equations/*.md` exactly the way `registry.py` reads demo packages:
the filename carries order and slug, the front matter carries title and topics.
Relevance is an intersection between a section's `topics` and a demo's, so
neither side had to learn about the other — adding a demo does not touch the
sheet, and adding a section does not touch any demo. The drawer's contents are
rendered server-side and fetched on first open, which keeps the client code to
plumbing and keeps every equation in exactly one place.

**No credentials, no database, no bulk data.** Demos generate their data at
runtime. If a demo ever needs a secret it belongs in an environment variable
read in `config.py`, with `.env` untracked. A demo that needs a database has
probably stopped being a demo.

**Everything in Docker.** The image owns every dependency; the host owns none.
`src/` is bind-mounted read-only so code can be edited without a rebuild and the
container can never write into the working tree. `PYTHONDONTWRITEBYTECODE=1`
keeps root-owned `__pycache__` directories out of it too.

## Where it would strain

* **Many concurrent users.** Each connection runs its physics in the server's
  asyncio loop. A few dozen is fine; hundreds would need the step moved to a
  worker thread or process, or the physics moved to the client.
* **Very large N.** The $O(N^2)$ pair search is the first thing that would have
  to go — a uniform grid is the obvious replacement, and `_resolve_collisions`
  is deliberately the only place that would change.
* **Three-dimensional demos.** Nothing in `core` assumes two dimensions, but the
  drawing modules would need a projection. That is a per-demo problem, which is
  the point of keeping drawing per-demo.
