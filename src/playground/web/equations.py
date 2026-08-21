"""The equation sheet.

Sections are Markdown files in ``web/content/equations/``, discovered the same
way demos are: drop a file in, it appears. The filename carries the order and
the slug (``30-thermodynamics.md`` -> order 30, slug ``thermodynamics``), and
the front matter carries the title and the topics it belongs to.

Those topics are matched against a demo's own ``topics``, so the sheet opens on
the sections relevant to whatever the student is looking at. Nothing here knows
the name of any demo, and no demo has to declare anything new.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Sequence

from playground.config import PACKAGE_ROOT
from playground.web import documents

EQUATIONS_DIR = PACKAGE_ROOT / "web" / "content" / "equations"

_FILENAME = re.compile(r"^(?P<order>\d+)[-_](?P<slug>[a-z0-9-]+)\.md$")


@dataclass(frozen=True)
class Section:
    """One block of the equation sheet."""

    slug: str
    title: str
    #: Demo topics this section is relevant to. Empty means "always useful" -
    #: constants and mathematics are never off-topic.
    topics: tuple[str, ...]
    order: int
    html: str

    def matches(self, topics: Sequence[str]) -> bool:
        """Is this section relevant to a demo tagged with ``topics``?"""
        return bool(self.topics) and bool(set(self.topics) & {t.lower() for t in topics})


def _load_section(path: Path) -> Section | None:
    match = _FILENAME.match(path.name)
    if match is None:
        return None
    document = documents.load(path)
    meta = document.meta
    topics = meta.get("topics") or ()
    if isinstance(topics, str):
        topics = [topics]
    return Section(
        slug=match["slug"],
        title=str(meta.get("title", match["slug"].replace("-", " ").title())),
        topics=tuple(str(topic).lower() for topic in topics),
        order=int(match["order"]),
        html=document.html,
    )


@lru_cache(maxsize=1)
def _sheet_cached(fingerprint: tuple[tuple[str, int], ...]) -> tuple[Section, ...]:
    del fingerprint  # cache key only: paths and their modification times
    sections = (_load_section(path) for path in sorted(EQUATIONS_DIR.glob("*.md")))
    return tuple(sorted((s for s in sections if s), key=lambda s: s.order))


def sheet() -> tuple[Section, ...]:
    """Every section, in order. Recompiled whenever a file on disk changes."""
    fingerprint = tuple(
        (path.name, path.stat().st_mtime_ns) for path in sorted(EQUATIONS_DIR.glob("*.md"))
    )
    return _sheet_cached(fingerprint)


def for_topics(topics: Iterable[str]) -> list[tuple[Section, bool]]:
    """Every section paired with whether it is relevant to ``topics``.

    Relevant sections come first and are the ones the drawer opens; the rest
    stay collapsed but present, because a student following a derivation should
    never have to leave the page to find a formula.
    """
    wanted = [topic.lower() for topic in topics]
    marked = [(section, section.matches(wanted)) for section in sheet()]
    return sorted(marked, key=lambda pair: (not pair[1], pair[0].order))
