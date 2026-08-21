---
title: How this works
---

# How this works

This site is a teaching repository as much as a set of demos. The architecture
is meant to be read.

## The shape of it

```
Makefile              the only entry point: make build / make up / make down
docker/               the image; every dependency lives in here, none on your machine
src/playground/
  core/               what a demo *is*: controls, readouts, a simulation
  registry.py         finds demos automatically; no list to maintain
  web/                HTTP, WebSocket, Markdown -> HTML. Knows about no demo.
  demos/
    ideal_gas/        one folder: physics, prose and drawing code together
    _template/        copy this to start a new one
tests/                physics tested as physics, with no web server involved
```

The rule that keeps this tidy: **imports flow one way.** `web` may import `core`;
`core` imports nothing of ours; a demo imports `core` and nothing else. No demo
has ever needed to know that another demo exists, and the web layer has never
needed to learn a demo's name.

## What happens when you open a demo

1. Python builds the page from the demo's own declaration — the sliders, the
   readouts and the prose are all generated from what the demo says about
   itself. No demo writes HTML.
2. The browser opens a WebSocket. The server creates one simulation *for you*;
   another student on another tab gets their own.
3. Thirty times a second the server advances the physics with NumPy and sends a
   snapshot. The browser's only job is to draw it. All the physics is Python.
4. Turning a knob sends one small message back. Nothing reloads.

## The equation sheet

The button on the right of every page slides out a reference sheet — mechanics,
waves, thermodynamics, electromagnetism, relativity, quantum, constants and the
mathematics that keeps appearing. Press <kbd>E</kbd> to open or close it,
<kbd>Esc</kbd> to close, and type in the box to filter.

It knows where you are. Each section declares the topics it belongs to, each
demo already declares its own, and the sections that match are opened and
flagged. Nothing on the demo side had to be added for that to work.

The sheet is eight Markdown files in `web/content/equations/`, discovered the
same way demos are: the filename gives the order and the slug, the front matter
gives the title and the topics. Adding a section means adding a file. There is
also a plain [/equations](/equations) page, which prints properly.

## Adding a demo

Copy `src/playground/demos/_template/` to a new folder, fill in four things —
metadata, a list of controls, a list of readouts, and a `Simulation` subclass
with `apply_controls`, `advance` and `snapshot` — write your `explanation.md`,
and the demo appears on the front page. There is no route to register, no list
to edit, no build step to run.

`docs/ADDING_A_DEMO.md` in the repository walks through it properly.

## Why the explanations are Markdown

Every word on this site lives in a `.md` file next to the code it explains, and
is compiled to HTML when you request the page. Fixing a sentence needs no build
and no restart, prose stays reviewable as prose in a pull request, and the
equations are real MathML — rendered on the server, no JavaScript library, works
with scripting switched off.

## What is deliberately not here

No credentials, no database, no user accounts, no large data files. A demo that
needs any of those has probably stopped being a demo.
