"""The YAML front-matter at the start of a Markdown file."""

import re

import yaml

FRONT_MATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n(?:---|\.\.\.)[ \t]*(?:\r?\n|\Z)", re.DOTALL)


def read_front_matter(text):
    """The YAML front-matter as a dict, scalars kept as written ({} if absent or invalid)."""
    match = FRONT_MATTER.match(text)
    if not match:
        return {}
    try:
        data = yaml.load(match.group(1), Loader=yaml.BaseLoader)
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def strip_front_matter(text):
    """The text without its front-matter (unchanged when it has none)."""
    return FRONT_MATTER.sub("", text, count=1)
