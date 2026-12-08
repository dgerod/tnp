"""The annotator's pure helpers, run with node in a stubbed page."""

import json
import shutil
import subprocess

import pytest

from tnp_cli.common.resource_locator import resource_path

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")

# Loads annotator.js in a context with just enough of a page for it to start: the document
# is still loading, so the UI is never built. Reads {"stored": ..., "page": ..., "call": ...,
# "args": ...} from stdin, where "page" holds the script tag's data-* attributes, and prints
# what window.__anotador[call](...args) returns.
HARNESS = r"""
const vm = require('vm'), fs = require('fs');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const store = { 'anotador:v1:/doc.html': input.stored };
const page = {
  document: { currentScript: { dataset: input.page || {} }, title: 'The Title',
              readyState: 'loading', addEventListener() {} },
  location: { pathname: '/doc.html' },
  localStorage: { getItem: k => store[k] ?? null, setItem() {} },
  MutationObserver: class { observe() {} disconnect() {} },
  setTimeout, clearTimeout,
};
page.window = page;
vm.createContext(page);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), page);
const result = page.window.__anotador[input.call](...(input.args || []));
process.stdout.write(JSON.stringify(result));
"""


def _call(call, *args, stored=None, page=None):
    script = resource_path("pandoc-templates", "assets", "annotator.js")
    result = subprocess.run(["node", "-e", HARNESS, script], capture_output=True, text=True,
                            encoding="utf-8",
                            input=json.dumps({"call": call, "args": list(args), "stored": stored,
                                              "page": page}))
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.mark.parametrize("severity", ["critical", "high", "medium", "low"])
def test_valid_severity_is_kept(severity):
    assert _call("normalize", {"id": "a", "exact": "x", "severity": severity})["severity"] == severity


@pytest.mark.parametrize("annotation", [
    {"id": "a", "exact": "x"},                          # no severity
    {"id": "a", "exact": "x", "severity": "urgent"},    # unknown severity
    {"id": "a", "exact": "x", "severity": None},
])
def test_missing_or_unknown_severity_is_medium(annotation):
    assert _call("normalize", annotation)["severity"] == "medium"


def test_color_from_before_severities_is_dropped():
    # Annotations saved before severities stored a color instead.
    annotation = {"id": "a", "exact": "x", "note": "n", "user": "u", "color": "pink"}
    assert _call("normalize", annotation) == {"id": "a", "exact": "x", "note": "n", "user": "u",
                                              "severity": "medium"}


def test_stored_annotations_are_normalized_on_load():
    stored = json.dumps([{"id": "a", "exact": "x", "color": "yellow"},
                         {"id": "b", "exact": "y", "severity": "critical"}])
    assert _call("load", stored=stored) == [{"id": "a", "exact": "x", "severity": "medium"},
                                            {"id": "b", "exact": "y", "severity": "critical"}]


@pytest.mark.parametrize("stored", [None, "not json"])
def test_load_without_valid_storage_is_empty(stored):
    assert _call("load", stored=stored) == []


PAGE = {"did": "DOC-1", "version": "A2", "date": "2026-11-03", "content": "0123456789ab",
        "tnp": "9.9.9"}


def test_export_identifies_the_document_by_its_metadata_only():
    data = _call("exportData", stored=json.dumps([{"id": "a", "exact": "x", "severity": "low"}]),
                 page=PAGE)
    assert set(data) == {"document", "exported", "annotations"}   # no page path or URL
    assert data["document"] == {"title": "The Title", **PAGE}
    assert data["annotations"] == [{"id": "a", "exact": "x", "severity": "low"}]


@pytest.mark.parametrize("theirs", [
    PAGE,
    {**PAGE, "tnp": "0.0.1"},                       # another tnp version is not a difference
    {k: v for k, v in PAGE.items() if k != "content"},   # exported before the content hash
    {"did": "", "version": "", "date": "", "content": ""},
    None,                                           # a bare list of annotations
])
def test_no_warning_for_the_same_document(theirs):
    assert _call("mismatch", theirs, page=PAGE) == ""


def test_another_document_wins_over_other_differences():
    message = _call("mismatch", {**PAGE, "did": "DOC-9", "version": "A1", "content": "x"}, page=PAGE)
    assert message == "These annotations were made on another document:\n\nDID: DOC-9 (file) / DOC-1 (this page)"


def test_another_version_does_not_mention_the_text():
    message = _call("mismatch", {**PAGE, "version": "A1", "date": "2026-10-01", "content": "x"},
                    page=PAGE)
    assert message == ("These annotations were made on another version of this document:\n\n"
                       "Version: A1 (file) / A2 (this page)\nDate: 2026-10-01 (file) / 2026-11-03 (this page)")


def test_text_changed_in_the_same_version():
    message = _call("mismatch", {**PAGE, "content": "ffffffffffff"}, page=PAGE)
    assert message == ("The text of this document has changed since these annotations were made, "
                       "but its version has not.")


def test_page_without_content_hash_does_not_warn_about_the_text():
    page = {k: v for k, v in PAGE.items() if k != "content"}
    assert _call("mismatch", {**PAGE, "content": "ffffffffffff"}, page=page) == ""


# A book whose two chapters repeat the same paragraph, so the text around the phrase is
# the same in both: only the heading it was made under tells them apart.
PARAGRAPH = (
    "Here the same long paragraph is repeated, and it appears in both chapters, word for word, "
    "with no change.\n")
CHAPTER_1 = "One\n" + PARAGRAPH
CHAPTER_2 = "Two\n" + PARAGRAPH
TEXT = CHAPTER_1 + CHAPTER_2
SECTIONS = [{"id": "one", "start": 0}, {"id": "two", "start": len(CHAPTER_1)}]
PHRASE = "appears in both"


def _annotation(start, **anchor):
    return {"id": "a", "exact": PHRASE, "prefix": TEXT[max(0, start - 32):start],
            "suffix": TEXT[start + len(PHRASE):start + len(PHRASE) + 32], **anchor}


def test_same_context_is_found_under_its_heading():
    start = TEXT.rindex(PHRASE)
    annotation = _annotation(start, section="two", offset=start - len(CHAPTER_1))
    assert _call("locate", annotation, TEXT, SECTIONS) == start


def test_same_context_under_the_first_heading():
    start = TEXT.index(PHRASE)
    assert _call("locate", _annotation(start, section="one", offset=start), TEXT, SECTIONS) == start


def test_annotation_without_heading_takes_the_first_match():
    # Annotations saved before the heading was recorded.
    start = TEXT.rindex(PHRASE)
    assert _call("locate", _annotation(start), TEXT, SECTIONS) == TEXT.index(PHRASE)


def test_same_heading_is_resolved_by_the_offset():
    text = "One\n" + PARAGRAPH + PARAGRAPH
    start = text.rindex(PHRASE)
    annotation = {"id": "a", "exact": PHRASE, "prefix": text[start - 32:start],
                  "suffix": text[start + len(PHRASE):start + len(PHRASE) + 32],
                  "section": "one", "offset": start}
    assert _call("locate", annotation, text, [{"id": "one", "start": 0}]) == start


def test_better_context_wins_over_the_heading():
    # In another version the text moved to another chapter: the matching text is preferred.
    text = "One\nNothing to see here: appears in both, really.\nTwo\n" + PARAGRAPH
    sections = [{"id": "one", "start": 0}, {"id": "two", "start": text.index("Two")}]
    start = TEXT.rindex(PHRASE)
    annotation = _annotation(start, section="one", offset=0)
    assert _call("locate", annotation, text, sections) == text.rindex(PHRASE)


def test_text_not_in_the_page_is_not_found():
    assert _call("locate", {"id": "a", "exact": "missing"}, TEXT, SECTIONS) == -1


def test_unchanged_text_around_fits():
    start = TEXT.rindex(PHRASE)
    assert _call("fits", _annotation(start), TEXT, start) is True


def test_text_at_the_start_of_the_page_fits():
    # Fewer than 32 characters before it: the shorter prefix is all there is to match.
    start = TEXT.index("One")
    annotation = {"id": "a", "exact": "One", "prefix": "", "suffix": TEXT[3:35]}
    assert _call("fits", annotation, TEXT, start) is True


@pytest.mark.parametrize("edit", [("repeated", "copied"), ("word for word", "line by line")])
def test_changed_text_around_does_not_fit(edit):
    start = TEXT.index(PHRASE)
    annotation = _annotation(start)
    text = TEXT.replace(*edit)
    assert _call("fits", annotation, text, text.index(PHRASE)) is False
