"""The Markdown pipeline, including server-side maths."""

from __future__ import annotations

from playground.web.documents import render_inline, render_text


def test_inline_maths_becomes_mathml() -> None:
    html = render_text("The law is $PV = Nk_BT$ and it holds.")
    assert "<math" in html
    assert 'display="inline"' in html
    assert "$" not in html


def test_display_maths_is_centred_in_its_own_block() -> None:
    html = render_text("Before\n\n$$ E = mc^2 $$\n\nAfter")
    assert 'class="math math--display"' in html
    assert 'display="block"' in html


def test_maths_inside_code_is_left_alone() -> None:
    html = render_text("Write `$x$` for inline maths.")
    assert "<math" not in html
    assert "$x$" in html


def test_maths_inside_a_fenced_block_is_left_alone() -> None:
    html = render_text("```\n$$ x^2 $$\n```\n")
    assert "<math" not in html


def test_unparsable_latex_degrades_instead_of_exploding() -> None:
    html = render_text(r"Broken: $\frac{$")
    assert "math-error" in html


def test_admonitions_and_tables_render() -> None:
    html = render_text(
        '!!! exercise "Try this"\n    Predict first.\n\n'
        "| a | b |\n|---|---|\n| 1 | 2 |\n"
    )
    assert 'class="admonition exercise"' in html
    assert "<table>" in html


def test_front_matter_is_stripped_and_parsed() -> None:
    from pathlib import Path

    from playground.web.documents import _render  # noqa: PLC2701 - unit under test

    document = _render("---\ntitle: Hello\n---\n\nBody text.\n", Path("x.md"))
    assert document.title == "Hello"
    assert "---" not in document.html
    assert "Body text." in document.html


def test_render_inline_drops_the_wrapping_paragraph() -> None:
    assert render_inline("Just a tagline.") == "Just a tagline."


def test_every_shipped_document_renders() -> None:
    """A broken .md, or a formula the converter chokes on, must fail here -
    not in front of a lecture theatre."""
    from playground.config import PACKAGE_ROOT
    from playground.web import documents

    files = list(PACKAGE_ROOT.rglob("*.md"))
    assert files
    for path in files:
        html = documents.load(path).html
        assert html
        assert "math-error" not in html, f"{path.name} contains unparsable LaTeX"
