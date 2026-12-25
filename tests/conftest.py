"""Steps shared by the scenarios with and without a browser."""

import json
import re
from pathlib import Path

import markdown
import pytest
from pytest_bdd import given, parsers, then, when

EXAMPLES = Path(__file__).parent / "examples"


@pytest.fixture
def extensions():
    return []


@pytest.fixture
def settings():
    return {}


@pytest.fixture
def written(document):
    """The diagram sources as the author of the document wrote them."""
    found = re.findall(r"^```mermaid\n(.*?\n)```$", document, re.MULTILINE | re.DOTALL)
    assert found, "the document has no plain ```mermaid block to compare with"
    return found


@given("the Markdown document:", target_fixture="document")
def _(docstring):
    return docstring


@given(parsers.re(r"the Markdown text (?P<text>\".*\")"), target_fixture="document")
def _(text):
    # A JSON string, for whitespace a feature file cannot show.
    return json.loads(text)


@given("the official Pele example pages", target_fixture="pages")
def _():
    return sorted(EXAMPLES.glob("*.md"))


@given(parsers.parse('the official Pele examples of type "{kind}"'), target_fixture="document")
def _(kind):
    return (EXAMPLES / f"{kind}.md").read_text("utf-8")


@given(parsers.parse("the extensions {names} are also enabled"))
def _(extensions, names):
    extensions += names.split(", ")


@given(parsers.parse("the md_pele setting {name} is {value}"))
def _(settings, name, value):
    settings[name] = json.loads(value)


@when("the document is converted", target_fixture="output")
def _(document, extensions, settings):
    return markdown.markdown(
        document, extensions=["md_pele", *extensions], extension_configs={"md_pele": settings}
    )


@then(parsers.parse('the output does not contain "{text}"'))
def _(output, text):
    assert text not in output
