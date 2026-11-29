"""The annotator's pure helpers, run with node in a stubbed page."""

import json
import shutil
import subprocess

import pytest

from tnp_cli.common.resource_locator import resource_path

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")

# Loads annotator.js in a context with just enough of a page for it to start: the document
# is still loading, so the UI is never built. Reads {"stored": ..., "call": ..., "args": ...}
# from stdin and prints what window.__anotador[call](...args) returns.
HARNESS = r"""
const vm = require('vm'), fs = require('fs');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const store = { 'anotador:v1:/doc.html': input.stored };
const page = {
  document: { currentScript: null, readyState: 'loading', addEventListener() {} },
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


def _call(call, *args, stored=None):
    script = resource_path("pandoc-templates", "assets", "annotator.js")
    result = subprocess.run(["node", "-e", HARNESS, script], capture_output=True, text=True,
                            encoding="utf-8",
                            input=json.dumps({"call": call, "args": list(args), "stored": stored}))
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
