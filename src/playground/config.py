"""Application-wide paths and settings.

Deliberately tiny: this project has no credentials and no database. Anything
that ever *does* become a secret belongs in an environment variable read here,
never in a committed file.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = PACKAGE_ROOT / "web" / "templates"
STATIC_DIR = PACKAGE_ROOT / "web" / "static"
DEMOS_DIR = PACKAGE_ROOT / "demos"
DOCS_DIR = PACKAGE_ROOT.parents[1] / "docs"


@dataclass(frozen=True)
class Settings:
    """Runtime settings, all overridable from the environment."""

    environment: str = os.getenv("PLAYGROUND_ENV", "development")

    #: Frames pushed to the browser per second over the WebSocket.
    stream_fps: float = float(os.getenv("PLAYGROUND_STREAM_FPS", "30"))

    #: Hard ceiling on how far a single frame may advance the simulation, so a
    #: stalled client or a paused laptop can never trigger a huge catch-up step.
    max_frame_seconds: float = 0.25

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


settings = Settings()
