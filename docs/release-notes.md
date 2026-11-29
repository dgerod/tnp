# Release notes

What is new for you in each version of tnp, newest first.

## 0.1.3 — UNRELEASED

### Fixed
- On Windows, printed documents now get the paper layout added in 0.1.2.
- `tnp check` accepts VS Code settings with comments and trailing commas, as
  VS Code does, instead of reporting that it cannot read them.
- If you open your notes in a VS Code workspace with several folders (a
  `.code-workspace` file), `tnp check` now checks the preview setting in that
  file, which is the one VS Code uses there.

## [0.1.2](https://github.com/dgerod/tnp/compare/v0.1.1...v0.1.2) — 2026-11-19

### Added
- Documents print well on paper: the metadata and the table of contents come
  first, tables are not cut in half between pages and their headers repeat on
  each page, figures and headings stay with their text, and images have a
  sensible size. In a book, each chapter starts on a new page. ([#9](https://github.com/dgerod/tnp/issues/9))
- Tall images no longer fill the screen: they are shown smaller and centered.
  Click one to see it in full. ([#8](https://github.com/dgerod/tnp/issues/8))
- You can use emphasis, code, links and quotes inside `::tnp-todo{...}`.

## [0.1.1](https://github.com/dgerod/tnp/releases/tag/v0.1.1) — 2026-11-04

### Added
- Write your notes in Markdown and build them with the `tnp` command into a
  single HTML file that you can share, open without internet and print to PDF.
  Build one note as a report, or several chapters as a book.
- Each document shows its ID, version, date and keywords in a sidebar, next to
  a table of contents that stays in view and can be folded and unfolded.
- Diagrams with PlantUML and Mermaid, written in the note or taken from a file
  (`::tnp-puml{...}`, `::tnp-mmd{...}`).
- Mathematical formulas in LaTeX.
- Citations from a BibTeX file, with a numbered list of references that link
  back to where they are cited.
- Mark remarks and pending work in the text with `::tnp-todo{...}` and
  `::: tnp-todo`.
- Click an image to see it full screen.
- Readers can highlight text and add notes to the HTML, see them all in a side
  panel, and export them to a file to send them back to you. Importing notes
  made on another version of the document asks first.
- Preview your notes in VS Code as you write them, with Markdown Preview
  Enhanced.
- A user manual, a troubleshooting guide, and an example book and reports to
  start from.
