# Working rules for this repository

Read before doing anything here. These are not preferences; they are the
constraints the project is built on, and several of them exist because breaking
them has already cost time.

---

## 1. Nothing is ever installed on the host machine

**Non-negotiable.** Every dependency of this project lives inside the Docker
image and nowhere else.

* No `pip install`, `apt install`, `npm install`, `brew install`, `cargo
  install` on the host. Not "just to check something". Not in a virtualenv.
* New dependency → add it to `docker/requirements.txt` → `make build`. It lives
  there, not at the repo root, because the image is the only thing that ever
  installs anything: the dependency list is part of the environment, and
  `docker/` is where the environment is defined.
* Need to run Python, pytest, or a one-off script? Run it in the container:
  `make shell`, or `docker compose -f docker/compose.yaml run --rm --no-deps web <cmd>`.
* Scratch scripts go in a temp directory and are mounted into the container,
  never installed into it or onto the host.

The only things the host is allowed to have are `git`, `make`, and Docker.

## 2. The Makefile is the only entry point

`make build`, `make up`, `make down`, plus `logs`, `shell`, `test`, `urls`,
`clean`. If a new operation is worth doing twice, it becomes a Make target — not
a command in a README that people paste from.

`src/` is bind-mounted **read-only** into the container. The container must never
write into the working tree; that is why `PYTHONDONTWRITEBYTECODE=1` is set.

## 3. Commits are authored by a human

**Never add LLM attribution to a commit, a PR, or a code comment.** No
`Co-Authored-By: Claude`, no `Co-Authored-By:` any other model or assistant, no
"Generated with Claude Code", no `Claude-Session:` trailer, no bot emoji footer.

Write the commit message as the author would: what changed, why, and what it
cost. Nothing about who or what typed it.

## 4. Architecture: imports flow one way

```
demos/*  ──▶  core          web  ──▶  core, registry
```

* `core/` imports nothing else of ours. It defines what a demo *is*.
* A demo imports `core` and **nothing else** — never `web`, never another demo.
* `web/` never names a specific demo. Every route is generic.
* A demo is one self-contained folder: physics, prose, drawing code.
* Demos are discovered, not registered. There is no list to edit.

If a change needs this rule broken, the change is wrong. This is what keeps demo
number ten from making a mess of demo number one.

## 5. Physics files know nothing about the web

`simulation.py` imports NumPy and `core`. If `fastapi`, `json` or a request
object appears in one, something has gone wrong. This is what makes the physics
testable with plain pytest and readable by a student.

`apply_controls()` must clamp everything. A stale browser tab can send any value
at all, and an integrator handed a bad number produces NaNs for the rest of the
session.

## 6. Every demo must be tested against the claim it makes on screen

Not against something adjacent to it. If the page says $PV$ stays constant when
only $V$ changes, there must be a test that compresses the box and asserts
exactly that.

This rule is here because it was learnt the hard way. The ideal gas demo shipped
with atoms at argon's real van der Waals radius, which in a 20 nm box put the
packing fraction at 4–11%: $PV$ rose 17% during an isothermal compression, in a
demo whose entire point is that it does not. Every test passed. They tested
pressure at *fixed* volume, a pressure *ratio* with a tolerance wide enough to
swallow the error, and temperature behaviour — everything except the headline.

Corollary: when a simulation deviates from the law it is demonstrating, that is
a defect in the default configuration until proven otherwise. Do not write a
test that enshrines the deviation as expected behaviour because there is a
plausible physical story for it.

## 7. Check the dimensionless number, not the realistic input

Choosing a parameter because it is *realistic* is not the same as choosing it
because it puts the model in the right *regime*. Real van der Waals radii are
realistic; the packing fraction they produced is what decided whether the demo
was showing an ideal gas. Before defaulting a parameter, work out the
dimensionless group that governs the claim and check its value.

## 8. Explanations are Markdown, next to the code they explain

`content/explanation.md` per demo, `content/notes.md` for instructor notes,
compiled to HTML on request. Maths is `$inline$` and `$$display$$`, rendered to
MathML on the server — no MathJax, no KaTeX, no build step.

Use direct HTML only where Markdown genuinely cannot express it.

Every explanation ends with a section — "Where this model breaks down" — stating
the assumptions, the range over which they hold, and which control pushes the
model outside it. A write-up that never states the limits of its model teaches
the wrong lesson about simulations.

Write about the model in the language of validity, not virtue: a model is
*accurate* or *applicable* over some domain and *breaks down* outside it. It is
never "honest" or "dishonest" — that language implies an intent the mathematics
does not have, and it obscures the actual question, which is where the
approximation fails and by how much.

## 9. No credentials, no database, no bulk data

None are needed. If a credential ever is, it goes in an environment variable
read in `config.py`, with `.env` untracked — never in a committed file. Demos
generate their data at runtime; nothing large belongs in git.

---

## Quick reference

```bash
make build          # rebuild the image (after requirements.txt changes)
make up             # start:  http://localhost:8000
make down           # stop and remove the container
make test           # pytest, inside the container
make shell          # a shell, inside the container
make urls           # list every demo the server exposes
```

Adding a demo: copy `src/playground/demos/_template/`, fill in four things, done.
See `docs/ADDING_A_DEMO.md` and `docs/ARCHITECTURE.md`.
