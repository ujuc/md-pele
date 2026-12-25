"""Python-Markdown extension that draws Mermaid diagrams in the browser with Pele."""

import html
import json
import re
from typing import Any

from markdown import Markdown
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

VERSION = "1.13.0"
INTEGRITY = "sha384-vDPV1LDXGIwjU5/gMUtHbn/WAmwRmOgkQpiq+Rm4d/BPTsdfpIUpvi2xVET6z85W"
URL = f"https://cdn.jsdelivr.net/npm/pele@{VERSION}/dist/pele.global.js"

# Matches every fence, not only mermaid ones, so a mermaid block quoted inside a longer fence
# stays code. Possessive quantifiers keep a long ~~~~ line from matching as a shorter fence, and like
# fenced_code the info string may contain backticks only inside {...}.
FENCE = re.compile(
    r"^(?P<fence>`{3,}+|~{3,}+)(?P<info>[^\n`]*|[ ]*\{[^\n]*\}[ ]*)\n(?P<code>.*?)^(?P=fence)[ ]*$",
    re.MULTILINE | re.DOTALL,
)


class PelePreprocessor(Preprocessor):
    md: Markdown

    def __init__(self, md: Markdown, script: str) -> None:
        super().__init__(md)
        self.script = script

    def run(self, lines: list[str]) -> list[str]:
        found = False

        def replace(match: re.Match[str]) -> str:
            nonlocal found
            if match["info"].strip() not in ("mermaid", "Mermaid"):
                return match[0]
            found = True
            source = html.escape(match["code"], quote=False)
            # An HTML parser drops one newline right after <pre>; the spare one keeps the source's.
            placeholder = self.md.htmlStash.store(f'<pre class="mermaid">\n{source}</pre>')
            return f"\n{placeholder}\n"

        text = FENCE.sub(replace, "\n".join(lines))
        if found:
            text += f"\n\n{self.md.htmlStash.store(self.script)}"
        return text.split("\n")


class PeleExtension(Extension):
    def __init__(self, **kwargs: Any) -> None:
        self.config = {
            "url": [URL, "Where to load pele.global.js from"],
            "options": [{}, "JSON-serialisable options for pele.mount()"],
        }
        super().__init__(**kwargs)

    def extendMarkdown(self, md: Markdown) -> None:
        url = self.getConfig("url")
        # crossorigin is required for the browser to check the hash of a file from another origin.
        integrity = f' integrity="{INTEGRITY}" crossorigin="anonymous"' if url == URL else ""
        options = json.dumps(self.getConfig("options") or {}).replace("<", "\\u003c")
        # Drawing in a <div> keeps the page's code block font, colors and clipping off the diagram, and
        # leaves nothing for the script of a second converted document on the page to draw again.
        script = f"""<script src="{html.escape(url)}"{integrity}></script>
<script>
if (window.pele?.mount) for (const pre of document.querySelectorAll('pre.mermaid')) {{
  const div = document.createElement('div');
  div.className = 'mermaid';
  pre.replaceWith(div);
  pele.mount(div, pre.textContent, {options});
}}
</script>"""
        # Just before fenced_code (25), which would otherwise turn the diagrams into code blocks.
        md.preprocessors.register(PelePreprocessor(md, script), "pele", 26)


def makeExtension(**kwargs: Any) -> PeleExtension:
    return PeleExtension(**kwargs)
