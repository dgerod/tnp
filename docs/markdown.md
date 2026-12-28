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

The output is HTML, so pandoc drops the LaTeX commands that format text, such as `\textbf{...}`: use Markdown for that. LaTeX equations do work, see [Mathematics](#mathematics).

There is one restriction: a report takes its title from its only `#` heading, and a `title:` field in the front-matter is rejected. See [Metadata fields](user-manual.md#metadata-fields).

## Common Pandoc syntax

This is not specific to `tnp`. It is a summary of what notes use most; the full syntax is in [Pandoc's manual](https://pandoc.org/MANUAL.html#pandocs-markdown).

### Mathematics

Formulas are written in LaTeX, inside a sentence or on their own:

```markdown
The capacity is $C = B \log_2(1 + S/N)$.

$$
H(X) = -\sum_i p_i \log_2 p_i
$$

\begin{align}
a &= b + c \\
d &= e
\end{align}
```

Do not leave spaces next to the `$` of an inline formula: `$ x $` is left as text. `\(x\)` is not a formula either.

### Citations

With a `bibliography` in the metadata, a work is cited by its BibTeX key:

```markdown
Pandoc converts between many formats [@pandoc]. Several works go together [@knuth; @shannon1948].
```

How to set the bibliography and place the list of references is in [Citations and references](user-manual.md#citations-and-references) in the user manual.

### Footnotes

```markdown
The service was restarted twice[^restarts], and once by hand^[After the update.].

[^restarts]: On Monday and on Thursday.
```

In a book, use a different label in each chapter: a repeated label shows the wrong text ([#27](https://github.com/dgerod/tnp/issues/27)).

### Tables

```markdown
| Service | Port |
|---------|-----:|
| Web     |   80 |
| SSH     |   22 |

: Open ports
```

The colons in the second line set the alignment. The last line is the caption, and it is optional.

## Remarks

The `tnp-todo` tag highlights a remark or pending work, so that it stands out from the text. It has two forms.

A short remark goes inside a sentence:

```markdown
The service restarts in 30 seconds ::tnp-todo{measure it again}.
```

- The content can have any character except a closing brace `}`.
- It can use inline Markdown, such as `**bold**`, `` `code` `` or links.
- A line can have several tags. An empty one, `::tnp-todo{}`, is valid.

A longer remark goes in a block (a Pandoc fenced div), which can have several paragraphs, lists and other Markdown:

```markdown
::: tnp-todo
Pending:

- Review the **limits**.
- Add the results.
:::
```

Neither form is recognized inside code.

## Diagrams

A diagram is written in a code block with the `mermaid` or `plantuml` class:

````markdown
```mermaid
flowchart LR
  A --> B
```
````

or in its own file, imported with a tag:

```markdown
::tnp-mmd{diagrams/flow.mmd}

::tnp-puml{diagrams/schema.puml}
```

| Tag | Diagram | Extensions |
|---|---|---|
| `::tnp-mmd{path}` | Mermaid | `.mmd`, `.mermaid` |
| `::tnp-puml{path}` | PlantUML | `.puml`, `.plantuml` |

- The tag must be alone in its paragraph. Inside a sentence it is left as plain text.
- The path is relative to the document, as in Markdown images. In a book, it is relative to the directory of `book.yaml`. An absolute path is also accepted.
- The file must have one of the extensions of its tag.

The tools that diagrams need, and what happens when one fails, are in [Diagrams](user-manual.md#diagrams) in the user manual.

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
