"""Draw Pele's official examples in a real browser, with Pele loaded from the CDN."""

import re
from pathlib import Path

import markdown
import pytest

EXAMPLES = sorted((Path(__file__).parent / "examples").glob("*.md"))
OUTPUT = Path(__file__).parent / "output"


def write_page(name, *bodies):
    OUTPUT.mkdir(exist_ok=True)
    path = OUTPUT / f"{name}.html"
    path.write_text(
        f'<!doctype html><meta charset="utf-8"><title>{name}</title>\n' + "\n<hr>\n".join(bodies),
        encoding="utf-8",
    )
    return path.as_uri()


def convert(text, **config):
    return markdown.markdown(
        text,
        extensions=["meta", "fenced_code", "md_pele"],
        extension_configs={"md_pele": config},
    )


def fence(source):
    return f"```mermaid\n{source}\n```\n"


def test_all_official_examples_are_present():
    count = sum(p.read_text("utf-8").count("```mermaid\n") for p in EXAMPLES)
    assert (len(EXAMPLES), count) == (32, 601)


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda p: p.stem)
def test_official_examples_are_drawn(page, example):
    text = example.read_text("utf-8")
    sources = re.findall(r"^```mermaid\n(.*?)\n```$", text, re.MULTILINE | re.DOTALL)
    page_errors = []
    page.on("pageerror", page_errors.append)

    page.goto(write_page(example.stem, convert(text)))

    # Each block must look exactly like the original source mounted by Pele directly.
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
        sources,
    )
    assert drawn == [True] * len(sources)
    assert page_errors == []


def test_source_survives_when_the_cdn_is_unreachable(page):
    text = (EXAMPLES[0].parent / "flowchart.md").read_text("utf-8")
    page_errors = []
    page.on("pageerror", page_errors.append)
    page.route("**/pele.global.js", lambda route: route.abort())
    page.goto(write_page("no-cdn", convert(text)))
    shown = page.locator("pre.mermaid").all_text_contents()
    assert [s.rstrip("\n") for s in shown] == [
        s.rstrip("\n")
        for s in re.findall(r"^```mermaid\n(.*?)\n```$", text, re.MULTILINE | re.DOTALL)
    ]
    assert page_errors == []


@pytest.mark.parametrize(
    ("css", "font"),
    [("body { font-family: Verdana }", "Verdana"), (":root { --pele-font: Georgia }", "Georgia")],
)
def test_labels_use_the_page_font(page, css, font):
    page.goto(write_page("font", f"<style>{css}</style>", convert(fence("flowchart LR\n A-->B"))))
    label = page.locator("svg.pele text").first
    assert label.evaluate("e => getComputedStyle(e).fontFamily") == font


def test_code_block_styles_do_not_reach_the_diagram(page):
    css = (
        "<style>pre { background: #272822; color: #f8f8f2; overflow: auto; padding: 16px }</style>"
    )
    page.goto(write_page("pre-css", css, convert(fence("flowchart LR\n A-->B"))))
    assert page.locator("svg.pele").count() == 1
    assert page.evaluate("document.querySelector('svg.pele').closest('pre')") is None


def test_several_documents_on_one_page(page):
    one = convert(fence("flowchart LR\n accTitle: T\n A[첫째<br/>줄]-->B"))
    page.goto(write_page("several", one, one))
    assert page.locator(".mermaid svg.pele-flowchart").count() == 2
    ids = page.evaluate("[...document.querySelectorAll('svg [id]')].map(e => e.id)")
    assert ids and len(ids) == len(set(ids))
    assert "첫째" in page.locator(".mermaid").last.text_content()


def test_syntax_error_does_not_stop_the_next_diagram(page):
    page.goto(
        write_page("error", convert(fence("flowchart LR\n A--[") + "\n" + fence('pie\n "a": 1')))
    )
    blocks = page.locator(".mermaid")
    assert "Parse error on line 2" in blocks.first.text_content()
    assert blocks.last.locator("svg.pele-pie").count() == 1


def test_script_in_a_label_does_not_run(page):
    page.goto(
        write_page("xss", convert(fence('flowchart LR\n A["<script>window.hit = 1</script>x"]')))
    )
    assert page.locator("svg.pele-flowchart").count() == 1
    assert page.evaluate("window.hit") is None


def test_layout_follows_the_width_and_zoom_can_be_disabled(page):
    chain = "flowchart LR\n" + "\n".join(f" N{i}[node number {i}]-->N{i + 1}" for i in range(8))
    ratio = "(() => { const b = document.querySelector('svg.pele').viewBox.baseVal; return b.width / b.height })()"

    page.set_viewport_size({"width": 800, "height": 600})
    page.goto(write_page("resize", convert(fence(chain))))
    assert page.evaluate(ratio) > 1
    assert page.locator(".mermaid button").count() == 3
    page.set_viewport_size({"width": 360, "height": 600})
    page.wait_for_function(ratio + " < 1")

    page.set_viewport_size({"width": 800, "height": 600})
    page.goto(write_page("no-zoom", convert(fence(chain), options={"zoom": False})))
    assert page.locator("svg.pele-flowchart").count() == 1
    assert page.locator(".mermaid button").count() == 0
