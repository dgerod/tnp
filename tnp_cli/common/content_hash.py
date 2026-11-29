"""A short hash of a document's text, so the annotator can tell when it changed."""

import hashlib

from tnp_cli.common.front_matter import strip_front_matter

LENGTH = 12


def content_hash(texts):
    """Hash of the Markdown sources `texts`, in order, without their front-matter.

    The front-matter is left out because its fields (DID, version, date) are compared
    on their own. Line endings are normalized so a checkout with CRLF gives the same
    hash. Files imported by tags (diagrams) are not included.
    """
    digest = hashlib.sha256()
    for index, text in enumerate(texts):
        body = strip_front_matter(text).replace("\r\n", "\n").replace("\r", "\n")
        if index:
            digest.update(b"\0")
        digest.update(body.encode("utf-8"))
    return digest.hexdigest()[:LENGTH]
