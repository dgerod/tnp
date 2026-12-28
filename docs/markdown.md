---
title: tnp Markdown
subtitle: Technical Notes Publisher (tnp)
---

# tnp Markdown

`tnp` is a command-line tool that generates documents from its own Markdown. This document defines that Markdown. How to install `tnp` and build a document is in the [user manual](user-manual.md).

## Definition

**tnp Markdown is a superset of [Pandoc's Markdown](https://pandoc.org/MANUAL.html#pandocs-markdown).** What you can write there, you can write in `tnp`: tables, lists, footnotes, mathematics, citations, attributes and so on. `tnp` passes the text to pandoc and adds:

| Addition | Syntax |
|---|---|
| [Remarks](#remarks) | `::tnp-todo{...}` and `::: tnp-todo` |
| [Diagrams](#diagrams) | `mermaid` and `plantuml` code blocks, `::tnp-mmd{...}` and `::tnp-puml{...}` |
| [Links between chapters](#links-between-chapters) | `chapter.md#id` (pending) |

The output is HTML, so pandoc drops what only makes sense in another format, such as a raw LaTeX command (`\textbf{...}`).

There is one restriction: a report takes its title from its only `#` heading, and a `title:` field in the front-matter is rejected. See [Metadata fields](user-manual.md#metadata-fields).

## Remarks

A short remark goes inside a sentence, and a longer one in a block:

```markdown
The service restarts in 30 seconds ::tnp-todo{measure it again}.

::: tnp-todo
Pending:

- Review the **limits**.
- Add the results.
:::
```

Details: [The `tnp-todo` tag](user-manual.md#the-tnp-todo-tag).

## Diagrams

A diagram is written in a code block:

````markdown
```mermaid
flowchart LR
  A --> B
```
````

or imported from a file, with a tag alone on its line:

```markdown
::tnp-mmd{diagrams/flow.mmd}

::tnp-puml{diagrams/schema.puml}
```

Details: [Diagrams](user-manual.md#diagrams).

## Links between chapters

> **Pending:** see [#10](https://github.com/dgerod/tnp/issues/10). Today `build_book` copies these links as they are, and they do not work in the HTML. Until then, link with only the id (`#nas`), which works in the built book.

A link to a section of another chapter has the file and the id of the heading:

```markdown
See [the storage](hardware.md#nas).
```

The id is the one pandoc gives to the heading. If the heading starts with a number, or its text may change, set the id by hand:

```markdown
## 7. Network storage {#nas}
```

Use only ASCII letters, digits, `-` and `_` in these ids, starting with a letter.

| Link | Goes to |
|---|---|
| `#nas` | A section of the same chapter |
| `hardware.md#nas` | A section of another chapter |
| `hardware.md` | The start of another chapter |

## Editors

Any text editor can be used to write tnp Markdown. The configuration in `mpe/` lets VS Code preview it with Markdown Preview Enhanced (MPE): what `tnp` defines should be shown there.

The opposite is not true. MPE has features of its own that are not part of tnp Markdown, and the CLI does not support them. For example, MPE accepts `#7-network-storage` as the id of the heading above, and `tnp` does not.
