"""`build_report html` on the example report, with fake diagram tools."""

import re
import shutil

import pytest

from conftest import embedded_svgs

pytestmark = pytest.mark.skipif(shutil.which("pandoc") is None, reason="pandoc not installed")


@pytest.fixture
def report_html(tnp, examples_workspace):
    result = tnp("build_report", "html", "examples/report/example-report.md")
    assert result.returncode == 0, result.stdout + result.stderr
    return (examples_workspace / "build" / "example-report.html").read_text(encoding="utf-8")


def test_title_metadata_and_toc(report_html):
    assert '<h1 class="title">Example report</h1>' in report_html
    assert '<p class="author">Myself / The Universe</p>' in report_html
    assert "<dt>DID</dt><dd>002</dd>" in report_html
    assert '<p class="tnp-keywords"><span>Keywords:</span> tnp, example, report' in report_html
    assert 'href="#abstract"' in report_html


def test_paragraphs_are_not_wrapped(report_html):
    # The annotator finds highlights by their text: a line break that moves with any edit of
    # the paragraph would make them unfindable.
    assert ("Unlike a book, a report is a single Markdown file. Its title is the one top-level "
            "<code>#</code> heading above") in report_html


def test_metadata_values_are_kept_as_written(tnp, fake_workspace):
    (fake_workspace / "note.md").write_text(
        "---\ndid: 007\nversion: 1.10\ntags: [2024, x]\n---\n# Note\n", encoding="utf-8")
    result = tnp("build_report", "html", "note.md")
    assert result.returncode == 0, result.stderr
    html = (fake_workspace / "build" / "note.html").read_text(encoding="utf-8")
    assert "<dt>DID</dt><dd>007</dd>" in html
    assert "<dt>Version</dt><dd>1.10</dd>" in html
    assert '<p class="tnp-keywords"><span>Keywords:</span> 2024, x</p>' in html



def _content_attribute(html):
    return re.search(r'<script data-did[^>]* data-content="([0-9a-f]{12})"', html).group(1)


def test_content_hash_changes_with_the_text_only(tnp, fake_workspace):
    note = fake_workspace / "note.md"
    html = fake_workspace / "build" / "note.html"
    hashes = []
    for text in ("---\nversion: A1\n---\n# Note\n\nText.\n",
                 "---\nversion: A2\n---\n# Note\n\nText.\n",     # metadata only
                 "---\nversion: A2\n---\n# Note\n\nOther text.\n"):
        note.write_text(text, encoding="utf-8")
        result = tnp("build_report", "html", "note.md")
        assert result.returncode == 0, result.stderr
        hashes.append(_content_attribute(html.read_text(encoding="utf-8")))
    assert hashes[0] == hashes[1] != hashes[2]

def test_todo_tags(report_html):
    text = report_html.replace("\n", " ")
    assert '<span class="todo" style="color:black;background-color:yellow">check the figures</span>' in text
    assert ('<span class="todo" style="color:black;background-color:yellow">review <em>this</em> \u201cterm\u201d, '
            'the <strong>bold</strong> text and the <code>settings.yaml</code> file</span>') in text
    assert '<span class="todo" style="color:black;background-color:yellow">see the <a href="#links">Links</a> below</span>' \
        in text
    assert 'class="tnp-todo" style="color:black;background-color:yellow"' in report_html


def test_diagrams_and_image_are_embedded(report_html):
    svgs = embedded_svgs(report_html)
    assert sum("fake plantuml" in svg for svg in svgs) == 2  # fenced block + imported file
    assert sum("fake mermaid" in svg for svg in svgs) == 2
    assert any(">tnp</text>" in svg for svg in svgs)       # images/tnp-logo.svg


def test_diagrams_are_centered(tnp, fake_workspace):
    (fake_workspace / "diagrams").mkdir()
    (fake_workspace / "diagrams" / "flow.puml").write_text("A -> B\n", encoding="utf-8")
    (fake_workspace / "diagrams" / "flow.mmd").write_text("graph LR\n  A --> B\n", encoding="utf-8")
    (fake_workspace / "note.md").write_text(
        "# Note\n\n```plantuml\nX -> Y\n```\n\n```mermaid\ngraph LR\n  X --> Y\n```\n\n"
        "::tnp-puml{diagrams/flow.puml}\n\n::tnp-mmd{diagrams/flow.mmd}\n", encoding="utf-8")
    result = tnp("build_report", "html", "note.md")
    assert result.returncode == 0, result.stdout + result.stderr
    html = (fake_workspace / "build" / "note.html").read_text(encoding="utf-8")
    centered = [embedded_svgs(block.split("</div>", 1)[0])
                for block in html.split('<div class="tnp-image">')[1:]]
    assert len(centered) == 4 and all(len(svgs) == 1 for svgs in centered)
    svgs = [svgs[0] for svgs in centered]
    assert sum("fake plantuml" in svg for svg in svgs) == 2  # fenced block + imported file
    assert sum("fake mermaid" in svg for svg in svgs) == 2


def test_citations_and_math(report_html):
    assert 'href="#ref-shannon1948"' in report_html
    assert 'class="citation-backref"' in report_html
    assert "Shannon" in report_html
    assert "enableMenu: false" in report_html  # MathJax embedded


def test_output_goes_to_workspace_build_from_any_directory(tnp, examples_workspace):
    result = tnp("build_report", "html", "example-report.md",
                 cwd=examples_workspace / "examples" / "report")
    assert result.returncode == 0, result.stderr
    assert (examples_workspace / "build" / "example-report.html").is_file()
    assert not (examples_workspace / "examples" / "report" / "build").exists()


def test_report_without_bibliography(tnp, examples_workspace):
    result = tnp("build_report", "html",
                 "examples/report_no_biblio/example-report-no-biblio.md")
    assert result.returncode == 0, result.stderr
    html = (examples_workspace / "build" / "example-report-no-biblio.html").read_text(encoding="utf-8")
    assert 'id="refs"' not in html and 'class="citation"' not in html
    assert '<h1 class="title">Example report without bibliography</h1>' in html
    svgs = embedded_svgs(html)
    assert sum("fake plantuml" in svg for svg in svgs) == 2
    assert sum("fake mermaid" in svg for svg in svgs) == 2
    assert any(">tnp</text>" in svg for svg in svgs)


def test_biblio_option_overrides_front_matter(tnp, examples_workspace):
    report = examples_workspace / "examples" / "report"
    (report / "other.bib").write_text(
        "@misc{shannon1948, title={Overridden entry}, author={Someone, Else}, year={2000}}\n"
        "@misc{pandoc, title={P}, year={2000}}\n@misc{mmdc, title={M}, year={2000}}\n"
        "@misc{knuth1984, title={K}, year={2000}}\n", encoding="utf-8")
    result = tnp("build_report", "html", "examples/report/example-report.md",
                 "-b", "examples/report/other.bib")
    assert result.returncode == 0, result.stderr
    assert "Overridden entry" in (examples_workspace / "build" / "example-report.html").read_text(encoding="utf-8")


def test_pdf_is_rejected(tnp, examples_workspace):
    result = tnp("build_report", "pdf", "examples/report/example-report.md")
    assert result.returncode == 2
    assert "only builds html" in result.stderr


def test_wrong_extension_is_rejected(tnp, examples_workspace):
    result = tnp("build_report", "html", "examples/report/refs.bib")
    assert result.returncode == 2
    assert ".md" in result.stderr


def test_outside_a_workspace(tnp, workdir):
    (workdir / "note.md").write_text("# Note\n", encoding="utf-8")
    result = tnp("build_report", "html", "note.md")
    assert result.returncode == 1
    assert "no tnp workspace found" in result.stderr
