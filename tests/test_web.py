"""The web layer: pages, the JSON API, and the live stream."""

from __future__ import annotations

import json

from playground.registry import discover


def test_health(client) -> None:
    payload = client.get("/healthz").json()
    assert payload["status"] == "ok"
    assert payload["demos"] >= 10


def test_index_lists_every_demo(client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    for demo in discover():
        assert f'href="/demos/{demo.slug}"' in response.text


def test_about_page_renders(client) -> None:
    assert "Adding a demo" in client.get("/about").text


def test_demo_page_carries_its_spec_and_scripts(client) -> None:
    response = client.get("/demos/ideal-gas")
    assert response.status_code == 200

    marker = '<script id="demo-spec" type="application/json">'
    body = response.text
    spec = json.loads(body.split(marker)[1].split("</script>")[0])
    assert spec["slug"] == "ideal-gas"
    assert spec["clientModule"] == "/demos/ideal-gas/static/ideal-gas.js"
    assert spec["controls"] and spec["readouts"]


def test_demo_static_files_are_served_from_the_demo_package(client) -> None:
    response = client.get("/demos/ideal-gas/static/ideal-gas.js")
    assert response.status_code == 200
    assert "createRenderer" in response.text


def test_planned_demo_renders_its_specification(client) -> None:
    response = client.get("/demos/orbits")
    assert response.status_code == 200
    assert "not built yet" in response.text.lower()


def test_notes_page(client) -> None:
    assert "Learning objectives" in client.get("/demos/ideal-gas/notes").text
    assert client.get("/demos/orbits/notes").status_code == 404


def test_unknown_demo_is_a_friendly_404(client) -> None:
    response = client.get("/demos/no-such-demo")
    assert response.status_code == 404
    assert "Back to the demos" in response.text


def test_api_lists_demos(client) -> None:
    payload = client.get("/api/demos").json()
    assert {demo["slug"] for demo in payload} >= {"ideal-gas", "orbits"}


def test_websocket_streams_frames_and_accepts_controls(client) -> None:
    with client.websocket_connect("/ws/demos/ideal-gas") as socket:
        hello = socket.receive_json()
        assert hello["type"] == "hello"
        assert hello["spec"]["slug"] == "ideal-gas"

        frame = socket.receive_json()
        assert frame["type"] == "frame"
        assert frame["data"]["readouts"]["particle_count"] == 120
        assert len(frame["data"]["particles"]["x"]) == 120

        socket.send_json({"type": "controls", "values": {"particle_count": 40}})
        for _ in range(20):
            message = socket.receive_json()
            if message["type"] == "frame" and len(message["data"]["particles"]["x"]) == 40:
                break
        else:  # pragma: no cover - only reached if the control never landed
            raise AssertionError("the control change never reached the simulation")


def test_websocket_rejects_an_unknown_demo(client) -> None:
    import pytest
    from starlette.websockets import WebSocketDisconnect

    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/demos/nope") as socket:
            socket.receive_json()
