"""The roadmap: demos that are specified but not yet built.

Each entry below is a real page with a real write-up - the specification for the
demo, visible to students and to whoever builds it next. Listing them honestly
as unfinished beats hiding them in a TODO file.

This module exports ``DEMOS`` (plural) rather than ``DEMO``; the registry
accepts either. When one of these gets built, it moves out of here into its own
package under ``demos/`` - delete the tuple entry, move the Markdown, done.
"""

from pathlib import Path

from playground.core.demo import PlannedDemo

CONTENT_DIR = Path(__file__).resolve().parent / "content"

#: (slug, title, tagline, topics, order)
ROADMAP: tuple[tuple[str, str, str, tuple[str, ...], int], ...] = (
    (
        "projectile-motion",
        "Projectile Motion, With and Without Air",
        "The parabola you were taught, next to the trajectory a real ball follows.",
        ("mechanics", "kinematics"),
        20,
    ),
    (
        "orbits",
        "Orbits and Kepler's Laws",
        "Fire a satellite sideways and discover why the orbit is an ellipse.",
        ("mechanics", "gravitation"),
        30,
    ),
    (
        "coupled-oscillators",
        "Normal Modes of Coupled Oscillators",
        "Two masses, three springs, and the surprising claim that any motion is a sum of two.",
        ("mechanics", "oscillations"),
        40,
    ),
    (
        "resonance",
        "Resonance: The Damped Driven Oscillator",
        "Push at the right rhythm and a small force produces a huge response.",
        ("mechanics", "oscillations"),
        50,
    ),
    (
        "wave-interference",
        "Two-Slit Interference",
        "Where the bright fringes are, and why the answer is about path difference.",
        ("waves", "optics"),
        60,
    ),
    (
        "brownian-motion",
        "Brownian Motion and Diffusion",
        "One heavy particle kicked at random, and the emergence of $\\langle x^2 \\rangle = 2Dt$.",
        ("statistical mechanics", "transport"),
        70,
    ),
    (
        "electric-fields",
        "Charges, Fields and Potential",
        "Drag charges around and watch the field lines and equipotentials rearrange.",
        ("electromagnetism",),
        80,
    ),
    (
        "light-clock",
        "The Light Clock",
        "Time dilation derived from one moving mirror and the constancy of $c$.",
        ("relativity",),
        90,
    ),
    (
        "particle-in-a-box",
        "A Particle in a Box",
        "Why a confined quantum particle can only have certain energies.",
        ("quantum mechanics",),
        100,
    ),
)

DEMOS = tuple(
    PlannedDemo(
        slug=slug,
        title=title,
        tagline=tagline,
        topics=topics,
        order=order,
        content_dir=CONTENT_DIR,
    )
    for slug, title, tagline, topics, order in ROADMAP
)

__all__ = ["DEMOS", "ROADMAP"]
