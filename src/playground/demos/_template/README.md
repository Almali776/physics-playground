# Demo template

Copy this whole directory to start a new demo:

```bash
cp -r src/playground/demos/_template src/playground/demos/my_demo
```

Then, in the copy:

1. `demo.py` — set `slug`, `title`, `tagline`, `topics`, `order`; list your
   controls and readouts.
2. `simulation.py` — write the physics. No web imports belong in this file.
3. `content/explanation.md` — write the explanation, with `$maths$` if useful.
   Add `content/notes.md` for instructor notes if you want a notes page.
4. `static/<slug>.js` — rename it to match your slug and draw your snapshots.
   `static/<slug>.css` is optional and loaded automatically if present.
5. Add a test in `tests/` that checks the physics does what you claim.

Nothing else. No route to register, no list to edit — `make up` and it is there.

The leading underscore in `_template` is what keeps this directory from being
discovered as a demo, so it can stay here permanently as a reference.
