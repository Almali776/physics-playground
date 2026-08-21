"""The WebSocket loop that drives a live demo.

One connection = one browser tab = one private :class:`Simulation` instance.
Nothing is shared between students, so a knob turned in one tab cannot disturb
another, and closing the tab disposes of the simulation.

Wire protocol, deliberately small:

server -> client
    ``{"type": "hello",  "spec": {...}, "fps": 30}``   once, on connect
    ``{"type": "frame",  "time": 12.5, "data": {...}}``  every frame
    ``{"type": "status", "paused": true}``               on pause/resume/reset

client -> server
    ``{"type": "controls", "values": {"temperature": 300}}``
    ``{"type": "command",  "name": "pause" | "resume" | "reset"}``
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
from dataclasses import dataclass
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect

from playground.config import Settings
from playground.core.demo import Demo
from playground.core.simulation import Simulation

log = logging.getLogger(__name__)


@dataclass
class _Session:
    simulation: Simulation
    paused: bool = False
    simulated_time: float = 0.0


async def run_demo_stream(websocket: WebSocket, demo: Demo, settings: Settings) -> None:
    """Serve one browser for as long as it stays connected."""
    simulation = demo.create_simulation()
    if simulation is None:
        await websocket.close(code=1003, reason="This demo has no live simulation.")
        return

    await websocket.accept()
    session = _Session(simulation=simulation)

    await websocket.send_json(
        {"type": "hello", "spec": demo.as_dict(), "fps": settings.stream_fps}
    )

    stop = asyncio.Event()
    reader = asyncio.create_task(_read_client(websocket, session, stop))
    try:
        await _push_frames(websocket, session, settings, stop)
    except (WebSocketDisconnect, RuntimeError):
        # RuntimeError is what Starlette raises when a frame is sent into a
        # socket the student has just closed. It is the ordinary way a session
        # ends, not an error worth a traceback in the log.
        pass
    except Exception:  # noqa: BLE001 - one bad frame must not kill the server
        log.exception("Demo %s failed while streaming", demo.slug)
        with contextlib.suppress(Exception):
            await websocket.close(code=1011, reason="Simulation error.")
    finally:
        stop.set()
        reader.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await reader
        simulation.close()


async def _push_frames(
    websocket: WebSocket, session: _Session, settings: Settings, stop: asyncio.Event
) -> None:
    loop = asyncio.get_running_loop()
    interval = 1.0 / max(settings.stream_fps, 1.0)
    previous = loop.time()

    while not stop.is_set():
        started = loop.time()
        # Clamping matters: a backgrounded tab or a suspended laptop would
        # otherwise hand the integrator a multi-second step and blow it up.
        elapsed = min(started - previous, settings.max_frame_seconds)
        previous = started

        if not session.paused:
            session.simulation.advance(elapsed)
            session.simulated_time += elapsed * session.simulation.time_scale

        await websocket.send_json(
            {
                "type": "frame",
                "time": round(session.simulated_time, 4),
                "data": session.simulation.snapshot(),
            }
        )

        # Sleep off whatever is left of the frame budget; if the physics
        # overran it, yield briefly so the reader task still gets scheduled.
        await asyncio.sleep(max(interval - (loop.time() - started), 0.001))


async def _read_client(
    websocket: WebSocket, session: _Session, stop: asyncio.Event
) -> None:
    try:
        while True:
            message = await websocket.receive_json()
            _handle(message, session)
            if message.get("type") == "command":
                await websocket.send_json({"type": "status", "paused": session.paused})
    except (WebSocketDisconnect, RuntimeError, ValueError):
        pass
    finally:
        stop.set()


def _handle(message: dict[str, Any], session: _Session) -> None:
    kind = message.get("type")
    if kind == "controls":
        values = message.get("values")
        if isinstance(values, dict):
            session.simulation.apply_controls(values)
    elif kind == "command":
        name = message.get("name")
        if name == "pause":
            session.paused = True
        elif name == "resume":
            session.paused = False
        elif name == "reset":
            session.simulation.reset()
            session.simulated_time = 0.0
