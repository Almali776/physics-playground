"""The equation sheet: discovery, relevance, and that every formula renders."""

from __future__ import annotations

from playground.web import equations


def test_sections_are_discovered_in_order() -> None:
    sheet = equations.sheet()
    assert len(sheet) >= 7
    assert [section.order for section in sheet] == sorted(s.order for s in sheet)
    assert {"mechanics", "thermodynamics", "constants"} <= {s.slug for s in sheet}


def test_every_section_has_a_title_and_content() -> None:
    for section in equations.sheet():
        assert section.title
        assert "<math" in section.html, f"{section.slug} contains no equations"


def test_no_equation_fails_to_render() -> None:
    """A formula the converter cannot parse must not reach a lecture theatre.

    `render_latex` degrades unparsable LaTeX to a marked-up code span rather
    than raising, which is right at runtime and useless as a warning - so this
    is the test that turns a silent degradation into a loud failure.
    """
    for section in equations.sheet():
        assert "math-error" not in section.html, f"{section.slug} has unparsable LaTeX"


def test_relevance_follows_the_demo_topics() -> None:
    marked = dict(equations.for_topics(["thermodynamics", "statistical mechanics"]))
    by_slug = {section.slug: relevant for section, relevant in marked.items()}
    assert by_slug["thermodynamics"] is True
    assert by_slug["quantum"] is False


def test_relevant_sections_come_first() -> None:
    ordered = equations.for_topics(["quantum mechanics"])
    assert ordered[0][0].slug == "quantum"
    assert ordered[0][1] is True


def test_untagged_sections_are_never_marked_relevant() -> None:
    """Constants and mathematics are useful everywhere, so they are never
    'on topic' for one demo in particular - they simply stay in the list."""
    for section in equations.sheet():
        if not section.topics:
            assert section.matches(["thermodynamics"]) is False


def test_a_demo_with_no_topics_still_gets_the_whole_sheet() -> None:
    assert len(equations.for_topics([])) == len(equations.sheet())


# --- the web surface ------------------------------------------------------


def test_equation_page_renders(client) -> None:
    response = client.get("/equations")
    assert response.status_code == 200
    assert "Equation sheet" in response.text
    assert "<math" in response.text
    # The drawer would be redundant on the page that is already the sheet.
    assert 'id="equation-sheet-toggle"' not in response.text


def test_fragment_marks_the_sections_relevant_to_a_demo(client) -> None:
    response = client.get("/api/equations?topics=thermodynamics")
    assert response.status_code == 200
    assert 'data-slug="thermodynamics"' in response.text
    thermo = response.text.split('data-slug="thermodynamics"')[1].split("</details>")[0]
    assert "on topic" in thermo
    assert response.text.index('data-slug="thermodynamics"') < response.text.index(
        'data-slug="quantum"'
    )


def test_fragment_is_a_fragment(client) -> None:
    body = client.get("/api/equations").text
    assert "<html" not in body
    assert body.lstrip().startswith("<details")


def test_the_drawer_is_offered_on_every_ordinary_page(client) -> None:
    for path in ("/", "/about", "/demos/ideal-gas", "/demos/orbits"):
        body = client.get(path).text
        assert 'id="equation-sheet-toggle"' in body, path
        assert "/static/js/equation-sheet.js" in body, path


def test_the_drawer_knows_the_demo_topics(client) -> None:
    body = client.get("/demos/ideal-gas").text
    assert 'data-topics="thermodynamics,statistical mechanics"' in body


def test_unknown_topics_are_harmless(client) -> None:
    response = client.get("/api/equations?topics=,,%20,nonsense")
    assert response.status_code == 200
    assert "on topic" not in response.text
