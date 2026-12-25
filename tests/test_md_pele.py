import html
import re

import markdown
import pytest

import md_pele


def convert(text, *extra, **config):
    return markdown.markdown(
        text, extensions=["md_pele", *extra], extension_configs={"md_pele": config}
    )


def sources(output):
    return [
        html.unescape(s)
        for s in re.findall(r'<pre class="mermaid">\n(.*?)</pre>', output, re.DOTALL)
    ]


@pytest.mark.parametrize("fence", ["```", "~~~", "`````"])
@pytest.mark.parametrize("name", ["mermaid", "Mermaid", " mermaid  "])
def test_fence_becomes_pre(fence, name):
    out = convert(f"before\n{fence}{name}\ngraph LR\n\n  A-->B\n{fence}\nafter")
    assert sources(out) == ["graph LR\n\n  A-->B\n"]
    assert "<p>before</p>" in out and "<p>after</p>" in out


def test_source_is_escaped():
    out = convert('```mermaid\ngraph LR\n A["x<br/>y &amp; </pre><script>alert(1)</script>"]\n```')
    assert "<br/>" not in out and "alert(1)</script>" not in out
    assert sources(out) == ['graph LR\n A["x<br/>y &amp; </pre><script>alert(1)</script>"]\n']


def test_script_only_with_diagrams_and_only_once():
    assert "<script" not in convert("# title\n\n```python\nx\n```", "fenced_code")
    out = convert("```mermaid\na\n```\n\n```mermaid\nb\n```")
    assert out.count("<script src=") == 1 and out.count("pele.mount(") == 1
    assert "<p>" not in out


@pytest.mark.parametrize("extra", [(), ("fenced_code",), ("fenced_code", "codehilite"), ("extra",)])
def test_other_fences_are_untouched(extra):
    text = "```python\nx = 1\n```\n\n````markdown\n```mermaid\ngraph LR\n```\n````\n"
    assert convert(text, *extra) == markdown.markdown(text, extensions=list(extra))


@pytest.mark.parametrize(
    "before",
    ['```{.python title="`x`"}\nx\n```', "Title\n~~~~~~~~~~~~", "~~~~~~\nnot closed by\n~~~"],
)
def test_text_before_a_diagram_does_not_swallow_it(before):
    out = convert(f"{before}\n\n```mermaid\nA\n```\n\n~~~~~\n", "fenced_code", "attr_list")
    assert sources(out) == ["A\n"]


def test_unclosed_fence_is_untouched():
    text = "```mermaid\ngraph LR\n"
    assert convert(text) == markdown.markdown(text)


def test_default_url_is_pinned_with_integrity():
    out = convert("```mermaid\na\n```")
    assert f"/pele@{md_pele.VERSION}/" in out and f'integrity="{md_pele.INTEGRITY}"' in out


def test_custom_url_is_escaped_and_drops_integrity():
    out = convert("```mermaid\na\n```", url='/js/pele.js?a=1&b="')
    assert 'src="/js/pele.js?a=1&amp;b=&quot;"' in out and "integrity" not in out


def test_options_reach_mount_and_cannot_close_the_script():
    out = convert("```mermaid\na\n```", options={"zoom": False, "fontFamily": "</script>"})
    assert '{"zoom": false, "fontFamily": "\\u003c/script>"}' in out
    assert out.count("</script>") == 2


def test_instance_can_be_reused():
    md = markdown.Markdown(extensions=["md_pele"])
    assert "<script" in md.convert("```mermaid\na\n```")
    assert "<script" not in md.reset().convert("plain")
