# md-pele

A Python-Markdown extension that turns `mermaid` fences into blocks that
[Pele](https://pele.run/) draws in the reader's browser.

## Commands

```shell
uv sync
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest tests/test_md_pele.py      # no browser, no network
uv run playwright install chromium       # once per browser, before its scenarios
uv run pytest                            # adds the browser scenarios, in Chromium
uv run pytest tests/test_browser.py --browser firefox   # or webkit
uv run pytest -k syntax_error            # one scenario: its title in snake case
```

All of these are safe to run without asking. `uv sync` and `playwright install` download packages and
browsers into the user's caches. The browser scenarios only download Pele from cdn.jsdelivr.net and
write the pages they draw to `tests/output/`, which git ignores; they fail without network access, on
purpose. When one fails, open its page in `tests/output/`.

## Scenarios

- The tests are Gherkin scenarios in `tests/features/`, run by pytest-bdd.
- Write a scenario's document as a Markdown docstring. Use `Given the Markdown text "..."`, which takes
  a JSON string, only for whitespace a feature file cannot show: trailing spaces, CRLF, a document whose
  every line is indented.

## Official examples

- `tests/examples/*.md` are the pages of https://pele.run/examples, byte for byte. Leave them as fetched:
  no edits and no reformatting, which is why Ruff excludes the directory.
- The `Examples` tables in `tests/features/page.feature` and `tests/features/browser.feature` name every
  page, and `page.feature` holds the page and diagram counts. Update all three when pages are added or
  removed; a scenario fails until they match.

## Design

Read `docs/superpowers/specs/2026-12-25-md-pele-design.md` before changing what the extension emits or
which fences it converts. It records the approved design, the non-goals and the approaches that were
rejected, such as drawing the SVG at build time.

- `VERSION` and `INTEGRITY` in `src/md_pele/__init__.py` change together, with the examples fetched
  again. A hash that does not match makes the browser refuse the script.
- Plain `mermaid` and `Mermaid` fences open and close where Python-Markdown's `fenced_code` says. Fences
  indented in lists or quotes, and fences named through attributes such as `{.mermaid}`, are left alone
  on purpose; `README.md` lists these limits for users.

## Versions

- Versions are `YY.MM.PATCH` by release date: `26.12.0` is the first release of December 2026. Set one
  with `uv version <version>`, which updates `pyproject.toml` and `uv.lock` together.

## CI

- `.github/workflows/ci.yml` pins each action to a commit SHA with its tag in a comment, because a tag
  can be moved. Keep that form for a new action; Dependabot updates the pins.
- When the lower bound of `markdown` or `requires-python` in `pyproject.toml` changes, change the
  `markdown==` step and the Python matrix in the workflow with it.
