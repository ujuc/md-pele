# md-pele design

Approved on 2026-12-25.

## Intent

A Python-Markdown extension that takes the same input as
[markdown-mermaidjs](https://github.com/Lee-W/markdown-mermaidjs) (` ```mermaid ` blocks) and has
[Pele](https://pele.run/) draw the diagrams in the browser, loaded from a CDN.

## Non-goals

- Other hosts: no MkDocs plugin, no `pymdownx.superfences` formatter.
- Fences indented inside lists or quotes. `fenced_code` and markdown-mermaidjs do not support them either.
- Pele's `math`, `icons` and callback options. They take JavaScript functions, which a JSON option cannot carry.
- Rendering at conversion time, PNG output.

## Approaches

| | Gains | Costs |
|---|---|---|
| **Browser rendering from a CDN (picked)** | Everything `pele.mount()` does: relayout on resize, zoom, page fonts, error display. No JavaScript engine in Python | 220-270 kB on first view; no diagram without JavaScript or the CDN; syntax errors appear only in the browser |
| SVG at conversion time with an embedded engine | Works without JavaScript; errors at conversion time | An engine dependency and a vendored bundle; no relayout on resize |
| SVG at conversion time with Node | Pele's documented runtime | Node 20+ on every build machine; Pele has no CLI |

## Behaviour

1. A preprocessor at priority 26 runs just before `fenced_code` (25). It walks every top-level fence, so a
   mermaid block quoted inside a longer fence stays code, and replaces `mermaid`/`Mermaid` fences
   (backticks or tildes) with `<pre class="mermaid">`.
2. The source is HTML-escaped. Unescaped, `<br/>` would vanish from labels and `<script>` would run.
   A newline follows `<pre>`, because an HTML parser drops the first one and the source may start with
   a blank line.
3. If the document has a diagram, one `<script src>` and one inline script go at the end.
4. The inline script swaps each `<pre>` for a `<div class="mermaid">` and mounts the diagram there. The
   page's code block styles (monospace font, dark background, `overflow`) would otherwise reach the
   diagram. It also leaves nothing to draw twice when several converted documents share a page.
5. Pele is pinned to an exact version with a Subresource Integrity hash.

## Options

| Option | Default | Meaning |
|---|---|---|
| `url` | jsDelivr, pinned version | Where to load `pele.global.js` from. Changing it drops the integrity hash |
| `options` | `{}` | JSON-serialisable options passed to `pele.mount()` |

Options come from the site's configuration only, never from the diagram's author, as
[Pele's security page](https://pele.run/security) asks.

## Test environment

- Input: all of Pele's official example pages (32 types, 601 diagrams), stored unmodified in `tests/examples/`.
- Tests are Gherkin scenarios in `tests/features/`, run by pytest-bdd (BDD, asked for on 2026-12-25).
  Documents are written as they would be in Markdown; a JSON string is used only for whitespace a
  feature file cannot show. The examples tables name the 32 example types: update them, and the count
  in `page.feature`, when the examples are fetched again.
- Unit scenarios check the HTML. Browser scenarios (Playwright) convert each page, load Pele from the real CDN and
  check that every diagram is identical to the original source mounted by Pele directly.
- Ruff lints and formats, ty checks types, uv manages the environment and the lock file.
- The browser tests need network access and fail without it, on purpose.
- CI (GitHub Actions) runs the lint and type checks, the unit tests on every supported Python with the
  locked and the oldest supported Markdown, and the browser tests in Chromium, Firefox and WebKit.

## Upgrading Pele

Change `VERSION` and `INTEGRITY` in `src/md_pele/__init__.py`, fetch the examples again, and run the
tests. A wrong hash makes the browser refuse the script, so the drawing tests fail.
