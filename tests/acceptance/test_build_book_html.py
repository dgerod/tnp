"""`build_book html` on the example book, with fake diagram tools."""

import re
import shutil

import pytest

from conftest import embedded_svgs

pytestmark = pytest.mark.skipif(shutil.which("pandoc") is None, reason="pandoc not installed")


@pytest.fixture
def book_html(tnp, examples_workspace):
    result = tnp("build_book", "html", "examples/book/book.yaml")
    assert result.returncode == 0, result.stdout + result.stderr
    return (examples_workspace / "build" / "example-book.html").read_text(encoding="utf-8")


def test_title_and_metadata_from_book_yaml(book_html):
    assert '<h1 class="title">Example Book</h1>' in book_html
    assert "<dt>DID</dt><dd>001</dd>" in book_html
    assert "<dt>Date</dt><dd>2026-10-31</dd>" in book_html
    assert '<p class="tnp-keywords"><span>Keywords:</span> tnp, example, book, biblio, plantuml, mermaid, mathjax</p>' \
        in book_html



def test_content_hash_of_the_chapters(tnp, examples_workspace, book_html):
    def content(html):
        return re.search(r'<script data-did[^>]* data-content="([0-9a-f]{12})"', html).group(1)
    before = content(book_html)
    chapter = examples_workspace / "examples" / "book" / "chapter1_intro.md"
    chapter.write_text(chapter.read_text(encoding="utf-8") + "\nOne more sentence.\n", encoding="utf-8")
    result = tnp("build_book", "html", "examples/book/book.yaml")
    assert result.returncode == 0, result.stdout + result.stderr
    assert content((examples_workspace / "build" / "example-book.html").read_text(encoding="utf-8")) != before

def test_paragraphs_are_not_wrapped(book_html):
    # The annotator finds highlights by their text: see the report test of the same name.
    assert ("The result is written to <code>build/example-book.html</code> at the workspace root.") \
        in book_html


def test_toc_lists_chapters_in_order(book_html):
    chapters = ["#introduction", "#figures-and-diagrams", "#mathematics",
                "#notes-and-links", "#conclusions", "#references"]
    positions = [book_html.index('href="%s"' % anchor) for anchor in chapters]
    assert positions == sorted(positions)


def test_diagrams_and_image_are_embedded(book_html):
    svgs = embedded_svgs(book_html)
    assert sum("fake plantuml" in svg for svg in svgs) == 2  # fenced block + imported file
    assert sum("fake mermaid" in svg for svg in svgs) == 2
    assert any(">tnp</text>" in svg for svg in svgs)       # images/tnp-logo.svg


def test_todo_tags(book_html):
    text = book_html.replace("\n", " ")
    assert '<span class="todo" style="color:black;background-color:yellow">like this one</span>' in text
    assert ('<span class="todo" style="color:black;background-color:yellow">review <em>this</em> \u201cterm\u201d, '
            'the <strong>bold</strong> text and the <code>settings.yaml</code> file</span>') in text
    assert '<span class="todo" style="color:black;background-color:yellow">see the <a href="#links">Links</a> below</span>' \
        in text
    assert 'class="tnp-todo" style="color:black;background-color:yellow"' in book_html


def test_bibliography(book_html):
    for key in ("pandoc", "shannon1948", "mmdc", "knuth1984"):
        assert 'id="ref-%s"' % key in book_html
    # pandoc is cited three times: numbered return links.
    assert "↩︎3" in book_html or "↩3" in book_html


def test_missing_chapter_is_reported(tnp, examples_workspace):
    (examples_workspace / "examples" / "book" / "chapter3_math.md").unlink()
    result = tnp("build_book", "html", "examples/book/book.yaml")
    assert result.returncode == 1
    assert "chapter not found" in result.stderr
    assert not (examples_workspace / "build" / "example-book.html").exists()
