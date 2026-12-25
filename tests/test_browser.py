"""Scenarios drawn in a real browser, with Pele loaded from the CDN."""

import base64
import hashlib
import re
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

import md_pele

OUTPUT = Path(__file__).parent / "output"
# Width over height of the first diagram.
RATIO = "(() => { const b = document.querySelector('svg.pele').viewBox.baseVal; return b.width / b.height })()"

# Without it pytest-playwright would not run the scenarios once for each --browser.
pytestmark = pytest.mark.usefixtures("page")

scenarios("features/browser.feature")


@pytest.fixture
def styles():
    return []


# Listening has to start before any page is opened, whether or not the scenario asks about errors.
@pytest.fixture(autouse=True)
def page_errors(page):
    errors = []
    page.on("pageerror", errors.append)
    return errors


def open_page(page, request, *bodies):
    OUTPUT.mkdir(exist_ok=True)
    name = re.sub(r"\W+", "-", request.node.name).strip("-")
    path = OUTPUT / f"{name}.html"
    path.write_text(
        f'<!doctype html><meta charset="utf-8"><title>{name}</title>\n'
        # A scrollbar that appears while diagrams are added would change the width they fill.
        "<style>html { overflow-y: scroll }</style>\n" + "\n<hr>\n".join(bodies),
        encoding="utf-8",
    )
    page.goto(path.as_uri())


@given("the CDN is unreachable")
def _(page):
    page.route("**/pele.global.js", lambda route: route.abort())


@given(parsers.parse('Pele is loaded from the default URL with "{suffix}" added'))
def _(settings, suffix):
    settings["url"] = md_pele.URL + suffix


@given(parsers.parse('the page stylesheet "{css}"'))
def _(styles, css):
    styles.append(f"<style>{css}</style>")


@given(parsers.parse("a left-to-right flowchart of {count:d} nodes"), target_fixture="document")
def _(count):
    edges = "\n".join(f" N{i}[node number {i}]-->N{i + 1}" for i in range(count - 1))
    return f"```mermaid\nflowchart LR\n{edges}\n```"


@given(parsers.parse("a browser window {width:d} pixels wide"))
@when(parsers.parse("the browser window becomes {width:d} pixels wide"))
def _(page, width):
    page.set_viewport_size({"width": width, "height": 600})


@when("the Pele script is downloaded from the default URL", target_fixture="script")
def _(page):
    return page.request.get(md_pele.URL).body()


@when("the page is opened")
def _(page, request, styles, output):
    open_page(page, request, *styles, output)


@when(parsers.parse("the page is opened with {count:d} copies of the converted document"))
def _(page, request, output, count):
    open_page(page, request, *[output] * count)


@then("its SHA-384 hash is the pinned integrity value")
def _(script):
    digest = base64.b64encode(hashlib.sha384(script).digest()).decode()
    assert md_pele.INTEGRITY == f"sha384-{digest}"


@then("every diagram is identical to the one Pele draws from its source")
def _(page, written):
    # Pele seeds the wavy borders of cynefin diagrams with the diagram's ID, so their paths differ.
    drawn = page.evaluate(
        """sources => {
            const look = el => {
                const svg = el.querySelector('svg.pele');
                const html = svg?.outerHTML.replace(/pele-[a-z0-9]+-\\d+/g, 'ID');
                return svg?.matches('.pele-cynefin') ? html.replace(/ d="[^"]*"/g, '') : html;
            };
            return [...document.querySelectorAll('.mermaid')].map((el, i) => {
                const box = el.querySelector('svg.pele')?.getBoundingClientRect();
                const probe = document.body.appendChild(document.createElement('div'));
                pele.mount(probe, sources[i]);
                const same = look(probe) === look(el);
                probe.remove();
                return Boolean(box?.width && box.height && same) || el.textContent;
            });
        }""",
        written,
    )
    assert drawn == [True] * len(written)


@then("the page reports no errors")
def _(page_errors):
    assert page_errors == []


@then("every diagram block still shows its source exactly as written")
def _(page, written):
    assert page.locator("pre.mermaid").all_text_contents() == written


@then(
    parsers.re(r"the page shows (?P<count>\d+) (?P<kind>\w+) diagrams?"),
    converters={"count": int},
)
def _(page, count, kind):
    assert page.locator(f".mermaid svg.pele-{kind}").count() == count


@then(parsers.parse('the diagram labels use the font "{font}"'))
def _(page, font):
    label = page.locator("svg.pele text").first
    assert label.evaluate("e => getComputedStyle(e).fontFamily") == font


@then("no diagram is inside a pre element")
def _(page):
    assert page.locator("pre svg.pele").count() == 0


@then("no element ID is used twice")
def _(page):
    ids = page.evaluate("[...document.querySelectorAll('svg [id]')].map(e => e.id)")
    assert ids and len(ids) == len(set(ids))


@then(parsers.parse('the last diagram contains the text "{text}"'))
def _(page, text):
    assert text in page.locator(".mermaid").last.text_content()


@then(parsers.parse('the first diagram block shows "{text}"'))
def _(page, text):
    assert text in page.locator(".mermaid").first.text_content()


@then("the script in the label has not run")
def _(page):
    assert page.evaluate("window.hit") is None


@then("the diagram is wider than it is tall")
def _(page):
    assert page.evaluate(RATIO) > 1


@then("the diagram becomes taller than it is wide")
def _(page):
    page.wait_for_function(f"{RATIO} < 1")


@then(parsers.parse("the diagram has {count:d} zoom buttons"))
def _(page, count):
    assert page.locator(".mermaid button").count() == count
