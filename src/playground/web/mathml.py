"""LaTeX maths in Markdown, rendered to MathML on the server.

Why MathML rather than MathJax or KaTeX: the browser already knows how to draw
it. No JavaScript library, no web fonts, no build step, no network fetch - the
page arrives with the equations already in it, and it still works with
JavaScript switched off. Firefox, Safari and Chrome 109+ all render it natively.

Syntax, the usual one::

    inline maths: $PV = N k_B T$
    display maths:

    $$ \\frac{1}{2} m \\langle v^2 \\rangle = k_B T $$

Maths inside fenced code blocks and inline ``code spans`` is left alone, so a
write-up can quote the syntax without triggering it.
"""

from __future__ import annotations

import re

from latex2mathml.converter import convert as latex_to_mathml
from markdown import Markdown
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

_DISPLAY = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
_INLINE = re.compile(r"(?<!\\)\$(?!\s)((?:\\.|[^$\\\n])+?)(?<!\s)\$")
_CODE_SPAN = re.compile(r"(`+[^`]*`+)")
_FENCE = re.compile(r"^\s*(```|~~~)")


def render_latex(latex: str, *, display: bool) -> str:
    """Convert one LaTeX fragment to a MathML element.

    Anything latex2mathml cannot parse degrades to the original source in a
    ``<code>`` element rather than taking the whole page down - a broken formula
    in one paragraph should never blank a lecture page.
    """
    source = latex.strip()
    mode = "block" if display else "inline"
    try:
        mathml = latex_to_mathml(source, display=mode)
    except Exception:  # noqa: BLE001 - any parse failure degrades the same way
        kind = "math-error math-error--block" if display else "math-error"
        return f'<code class="{kind}" title="unparsed LaTeX">{source}</code>'

    if display:
        return f'<div class="math math--display">{mathml}</div>'
    return f'<span class="math math--inline">{mathml}</span>'


class _MathPreprocessor(Preprocessor):
    """Replace maths with stashed HTML before Markdown touches the text.

    Using ``htmlStash`` is what keeps ``\\frac{a}{b}`` from being mangled: the
    rendered MathML is swapped in only at the very end of the pipeline, so
    Markdown's emphasis and escaping rules never see the LaTeX.
    """

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for is_code, block in self._split_on_fences(lines):
            if is_code:
                out.extend(block)
                continue
            # Display maths first: it may span several lines, and consuming it
            # here stops the single-line inline pass from seeing half of it.
            text = self._render_display_blocks("\n".join(block))
            out.extend(self._render_line(line) for line in text.split("\n"))
        return out

    @staticmethod
    def _split_on_fences(lines: list[str]) -> list[tuple[bool, list[str]]]:
        """Partition the document into fenced-code and prose runs."""
        blocks: list[tuple[bool, list[str]]] = []
        current: list[str] = []
        in_fence = False
        for line in lines:
            if _FENCE.match(line):
                current.append(line)
                if in_fence:  # closing fence ends the code block
                    blocks.append((True, current))
                    current = []
                else:  # opening fence: flush the prose before it
                    blocks.append((False, current[:-1]))
                    current = [line]
                in_fence = not in_fence
            else:
                current.append(line)
        if current:
            blocks.append((in_fence, current))
        return blocks

    def _render_display_blocks(self, text: str) -> str:
        def replace(match: re.Match[str]) -> str:
            return self.md.htmlStash.store(render_latex(match.group(1), display=True))

        return _DISPLAY.sub(replace, text)

    def _render_line(self, line: str) -> str:
        if "$" not in line:
            return line

        def replace(match: re.Match[str]) -> str:
            return self.md.htmlStash.store(render_latex(match.group(1), display=False))

        # Split on code spans so `$x$` inside backticks survives untouched;
        # odd indices are the code spans themselves.
        parts = _CODE_SPAN.split(line)
        for index, part in enumerate(parts):
            if index % 2 == 0 and "$$" not in part:
                parts[index] = _INLINE.sub(replace, part)
        return "".join(parts)


class MathMLExtension(Extension):
    """Register the preprocessor ahead of everything else."""

    def extendMarkdown(self, md: Markdown) -> None:  # noqa: N802 - Markdown API
        # Priority 28 is load-bearing. It must be below `normalize_whitespace`
        # (30), which strips the control characters that mark a stashed block -
        # running before it silently destroys every equation on the page - and
        # above `fenced_code` (25), so that our own fence handling still sees
        # the fences.
        md.preprocessors.register(_MathPreprocessor(md), "playground-math", 28)
        md.registerExtension(self)


def makeExtension(**kwargs):  # noqa: N802 - Markdown entry-point convention
    return MathMLExtension(**kwargs)
