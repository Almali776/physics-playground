"""Markdown -> HTML, on the fly.

Every word of explanation in this project lives in a ``.md`` file next to the
demo it explains, and is compiled when the page is requested. Nobody has to
run a build step to fix a typo in a lecture note, and the prose stays reviewable
as prose in the diff.

Rendered output is cached on the file's modification time, so repeated views are
cheap while an edit on the host still shows up on the next reload.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import markdown
import yaml

from playground.web.mathml import MathMLExtension

_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)

_EXTENSIONS: list[Any] = [
    "extra",          # tables, footnotes, definition lists, attribute lists
    "admonition",     # the `!!! note` / `!!! exercise` blocks used by the demos
    "sane_lists",
    "smarty",
    "toc",
    "codehilite",
    MathMLExtension(),
]

_EXTENSION_CONFIGS: dict[str, dict[str, Any]] = {
    "toc": {"permalink": False, "toc_depth": "2-3"},
    "codehilite": {"guess_lang": False, "css_class": "codehilite"},
}


@dataclass(frozen=True)
class Document:
    """A rendered Markdown file."""

    path: Path
    html: str
    #: YAML front matter, if the file had any.
    meta: dict[str, Any] = field(default_factory=dict)
    #: Table of contents fragment produced by the ``toc`` extension.
    toc: str = ""

    @property
    def title(self) -> str | None:
        value = self.meta.get("title")
        return str(value) if value is not None else None


def _split_front_matter(raw: str) -> tuple[dict[str, Any], str]:
    match = _FRONT_MATTER.match(raw)
    if not match:
        return {}, raw
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    if not isinstance(meta, dict):
        meta = {}
    return meta, raw[match.end() :]


def _render(raw: str, path: Path) -> Document:
    meta, body = _split_front_matter(raw)
    # A fresh converter per call: python-markdown instances carry per-document
    # state (the HTML stash the maths extension uses), so they are not reusable.
    converter = markdown.Markdown(
        extensions=list(_EXTENSIONS),
        extension_configs=_EXTENSION_CONFIGS,
        output_format="html",
    )
    html = converter.convert(body)
    return Document(path=path, html=html, meta=meta, toc=getattr(converter, "toc", ""))


@lru_cache(maxsize=256)
def _render_cached(path: Path, mtime_ns: int) -> Document:
    del mtime_ns  # part of the cache key only
    return _render(path.read_text(encoding="utf-8"), path)


def load(path: Path) -> Document:
    """Render ``path``, reusing the cached result while the file is unchanged."""
    return _render_cached(path, path.stat().st_mtime_ns)


def load_optional(path: Path | None) -> Document | None:
    if path is None or not path.is_file():
        return None
    return load(path)


def render_text(raw: str) -> str:
    """Render a Markdown string that does not come from a file."""
    return _render(raw, Path("<string>")).html


def render_inline(raw: str) -> str:
    """Render a short fragment - a tagline, a label - without the wrapping ``<p>``.

    Lets a demo write ``$PV = Nk_BT$`` in its tagline and get real maths on the
    index page, with no template gymnastics.
    """
    html = render_text(raw).strip()
    if html.startswith("<p>") and html.endswith("</p>"):
        html = html[3:-4]
    return html
