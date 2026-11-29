from tnp_cli.common.content_hash import LENGTH, content_hash

BODY = "# Title\n\nSome text.\n"


def test_short_and_stable():
    value = content_hash([BODY])
    assert len(value) == LENGTH and int(value, 16) >= 0
    assert content_hash([BODY]) == value


def test_changes_when_the_text_changes():
    assert content_hash([BODY]) != content_hash([BODY.replace("Some", "Other")])


def test_front_matter_is_ignored():
    assert content_hash(["---\ndid: 001\nversion: A1\n---\n" + BODY]) == content_hash([BODY])
    assert content_hash(["---\nversion: A2\n---\n" + BODY]) == content_hash([BODY])


def test_line_endings_are_ignored():
    assert content_hash([BODY.replace("\n", "\r\n")]) == content_hash([BODY])


def test_chapter_order_and_boundaries_count():
    assert content_hash(["a", "b"]) != content_hash(["b", "a"])
    assert content_hash(["ab", "c"]) != content_hash(["a", "bc"])
