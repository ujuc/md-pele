# md-pele

A [Python-Markdown](https://python-markdown.github.io/) extension that draws Mermaid diagrams with
[Pele](https://pele.run/). It writes the diagram source into the page, and Pele, loaded from jsDelivr,
draws it in the browser.

## Install

md-pele is not on PyPI yet. Install it from a checkout of this repository:

```shell
uv pip install .
```

## Usage

````python
import markdown

text = """
```mermaid
flowchart LR
  A[Mermaid text] --> B[SVG]
```
"""

html = markdown.markdown(text, extensions=["md_pele", "fenced_code"])
````

`fenced_code` is only needed for your other code blocks.

## Options

| Option | Default | Meaning |
|---|---|---|
| `url` | jsDelivr, pinned version | Where to load `pele.global.js` from, for example your own server |
| `options` | `{}` | Options for [`pele.mount()`](https://pele.run/api#mount), such as `{"zoom": False}` |

Colors and fonts follow the [CSS variables of Pele](https://pele.run/theming) set on the page. A drawn diagram
is in a `<div class="mermaid">`.

## Limits

- Diagrams need JavaScript and access to the script. Without them readers see the diagram source.
- Wide diagrams with zoom buttons can be cut off in print. Set `options` to `{"zoom": False}` for pages
  meant for print.
- Mermaid blocks indented inside lists or quotes are not converted, and neither are fences named
  through attributes, such as `` ```{.mermaid} ``.
- Options that take JavaScript functions (`math`, `icons`) are not supported.

## Development

[uv](https://docs.astral.sh/uv/) manages the environment, [Ruff](https://docs.astral.sh/ruff/) lints and
formats, and [ty](https://docs.astral.sh/ty/) checks types.

```shell
uv sync
uv run ruff check
uv run ruff format --check
uv run ty check
uv run playwright install chromium
uv run pytest
```

The tests are Gherkin scenarios in `tests/features/`, run by
[pytest-bdd](https://pytest-bdd.readthedocs.io/); their steps are in `tests/conftest.py` and the two
`tests/test_*.py` files.

The browser scenarios draw every [official Pele example](https://pele.run/examples) with Pele from the CDN, so
they need network access. Open the pages they write to `tests/output/` to look at the result. Add
`--browser firefox` or `--browser webkit` to use another browser. `uv run pytest tests/test_md_pele.py`
runs only the scenarios that need neither a browser nor the network.

CI runs all of this on every pull request, in Chromium, Firefox and WebKit.

### Releasing

Versions are `YY.MM.PATCH`, and the month has no leading zero: January 2027 is `27.1.0`. Set the version
with `uv version <version>`, merge it into `main`, then tag that commit `v<version>` and push the tag. The
release workflow checks that the tag matches, tests the built files and publishes them to
[PyPI](https://pypi.org/project/md-pele/). A published version cannot be replaced, so a release that
went wrong is fixed by a new version, never by moving the tag.
