"""Scenarios that need neither a browser nor the network."""

import html
import json
import re
from pathlib import Path

import markdown
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

import md_pele

README = Path(__file__).parent.parent / "README.md"
DIAGRAM = "```mermaid\na\n```"

scenarios("features/fences.feature", "features/page.feature", "features/settings.feature")


def sources(output):
    found = re.findall(r'<pre class="mermaid">\n(.*?)</pre>', output, re.DOTALL)
    return [html.unescape(s) for s in found]


@given("a Markdown instance with md_pele", target_fixture="instance")
def _():
    return markdown.Markdown(extensions=["md_pele"])


@given("the md_pele options hold a Python function")
def _(settings):
    settings["options"] = {"icons": print}


@when("it converts a document with a diagram", target_fixture="first")
def _(instance):
    return instance.convert(DIAGRAM)


@when("after a reset it converts a document without one", target_fixture="second")
def _(instance):
    return instance.reset().convert("plain")


@when("the usage example in the README is run", target_fixture="output")
def _():
    scope = {}
    code = re.findall(
        r"^````python\n(.*?)^````$", README.read_text("utf-8"), re.MULTILINE | re.DOTALL
    )
    # The code is this repository's own README.
    exec(code[0], scope)  # noqa: S102
    return scope["html"]


@when(
    parsers.parse("the document is converted by a PeleExtension object with the options {options}"),
    target_fixture="output",
)
def _(document, options):
    extension = md_pele.PeleExtension(options=json.loads(options))
    return markdown.markdown(document, extensions=[extension])


@then("the diagram source is:")
def _(output, docstring):
    assert sources(output) == [docstring + "\n"]


@then("every diagram source is exactly as written")
def _(output, written):
    assert sources(output) == written


@then(parsers.parse('the output contains "{text}"'))
def _(output, text):
    assert text in output


@then("the output contains:")
def _(output, docstring):
    assert docstring in output


@then(
    parsers.re(r'"(?P<text>.+)" appears (?P<count>\d+) times? in the output'),
    converters={"count": int},
)
def _(output, text, count):
    assert output.count(text) == count


@then(
    parsers.re(
        r"the page has (?P<count>\d+) diagram blocks?, "
        "as many as fenced_code finds mermaid blocks"
    ),
    converters={"count": int},
)
def _(output, document, count):
    by_fenced_code = markdown.markdown(document, extensions=["fenced_code"])
    assert by_fenced_code.count("language-mermaid") == count
    assert output.count('<pre class="mermaid">') == count
    assert "language-mermaid" not in output
    assert output.count("<script src=") == min(count, 1)


@then("the output is the same as without md_pele")
def _(output, document, extensions):
    assert output == markdown.markdown(document, extensions=extensions)


@then("only the first output loads Pele")
def _(first, second):
    assert "<script" in first and "<script" not in second


@then(parsers.parse("they hold {diagrams:d} diagrams on {count:d} pages"))
def _(pages, diagrams, count):
    assert len(pages) == count
    assert sum(p.read_text("utf-8").count("```mermaid\n") for p in pages) == diagrams


@then("the examples tables name every page")
def _(pages):
    # A page missing from a table would not be converted or drawn, and nothing else would say so.
    for feature in ("page", "browser"):
        text = (README.parent / "tests" / "features" / f"{feature}.feature").read_text("utf-8")
        rows = re.findall(r"^ +\| (\w+) +\|$", text, re.MULTILINE)
        assert rows == ["type", *(p.stem for p in pages)]


@then("the script URL names the pinned Pele version")
def _(output):
    assert f'src="https://cdn.jsdelivr.net/npm/pele@{md_pele.VERSION}/' in output


@then("the script carries the pinned integrity hash")
def _(output):
    assert f'integrity="{md_pele.INTEGRITY}" crossorigin="anonymous"' in output


@then("converting the document raises a TypeError")
def _(document, settings):
    with pytest.raises(TypeError):
        markdown.markdown(document, extensions=["md_pele"], extension_configs={"md_pele": settings})
