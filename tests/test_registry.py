"""Discovery: adding a demo must be a matter of adding a folder."""

from __future__ import annotations

from playground.core.demo import Demo, SimulationDemo
from playground.registry import discover


def test_the_ideal_gas_demo_is_discovered() -> None:
    demo = discover().get("ideal-gas")
    assert isinstance(demo, SimulationDemo)
    assert demo.status == "ready"


def test_the_template_is_not_discovered() -> None:
    """Underscore-prefixed packages are scaffolding, not demos."""
    assert discover().get("template") is None


def test_slugs_are_unique_and_non_empty() -> None:
    slugs = [demo.slug for demo in discover()]
    assert all(slugs)
    assert len(slugs) == len(set(slugs))


def test_the_roadmap_is_listed_as_planned() -> None:
    planned = discover().planned()
    assert len(planned) == 9
    assert all(demo.create_simulation() is None for demo in planned)


def test_every_demo_has_an_explanation_to_render() -> None:
    for demo in discover():
        assert demo.explanation_path.is_file(), f"{demo.slug} has no explanation.md"


def test_every_ready_demo_declares_controls_readouts_and_a_renderer() -> None:
    for demo in discover().ready():
        assert demo.controls, f"{demo.slug} declares no controls"
        assert demo.readouts, f"{demo.slug} declares no readouts"
        assert demo.client_module, f"{demo.slug} has no drawing module"
        assert demo.static_dir is not None


def test_serialisation_carries_everything_the_page_needs() -> None:
    payload = discover().get("ideal-gas").as_dict()
    assert payload["slug"] == "ideal-gas"
    assert {control["key"] for control in payload["controls"]} >= {
        "box_width",
        "particle_count",
        "temperature",
    }
    assert all("origin" in readout for readout in payload["readouts"])


def test_demos_are_ordered_with_the_built_ones_first() -> None:
    demos: list[Demo] = list(discover())
    assert demos[0].slug == "ideal-gas"
