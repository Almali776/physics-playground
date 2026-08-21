"""Physics Playground - small, self-contained visualisations of physical concepts.

Layout
------
``playground.core``     framework: what a demo *is* (controls, readouts, simulation)
``playground.demos``    the demos themselves, one package each; auto-discovered
``playground.web``      HTTP/WebSocket layer, templates, markdown rendering

Nothing in ``core`` or ``web`` knows about any particular demo.
"""

__version__ = "0.1.0"
