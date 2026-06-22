# AGENTS — md2html Project Conventions and Edge Cases

## Branch Conventions

- `<topic>-tutorial` — Markdown source files
- `<topic>-html` — generated HTML output files
- Before creating any files, verify the current branch matches the task. Create the appropriate branch from `test` (or `master`) first.

## Markdown Conventions

All Markdown source files must follow **CommonMark** (<https://spec.commonmark.org/>) with **GFM** extensions (<https://github.github.com/gfm/>).

### CommonMark Rules

- Use **ATX headings** only (`# ` through `###### ` with a space after `#`). No setext headings.
- Surround all block-level elements (headings, lists, code blocks, tables, blockquotes, horizontal rules) with blank lines.
- Fenced code blocks use triple backticks `` ``` `` on their own line. The closing fence must have the same or fewer backticks than the opening fence.
- Code spans must use matching backtick delimiters. If the span contains a backtick, delimit with double backticks: `` ``literal ` backtick`` ``.
- Thematic breaks (`---`, `***`, `___`) must be preceded by a blank line to avoid ambiguity with setext heading underlines.
- Avoid accidental indented code blocks: do not indent paragraphs with 4+ spaces.

### GFM Rules

- Tables must have leading and trailing pipes on every row:

  ```markdown
  | Header | Header |
  | --- | --- |
  | Cell | Cell |
  ```

- Header separator rows use `---` with optional colons for alignment: `| :--- | :---: | ---: |`.
- Inline code inside table cells uses backticks normally.
- Pipe characters inside cell content must be escaped as `\|`.

### Conventions

- The first `# heading` in a document is treated as the document title and rendered in the HTML header `<h1>`, not in the body content.
- Callout markers (`[!INFO]`, `[!WARNING]`, `[!DANGER]`) appear as the first line of a blockquote.
- YAML front matter is delimited by `---` at the very start of the file, before any other content.

### Heading Context

Before writing or editing a Markdown file, audit all headings to ensure they form a proper hierarchy (see spec.md §13.6). Rules:

1. **No level skips** — a heading must not jump more than one level deeper (e.g. `##` → `####` without `###`).
2. **Children at correct depth** — sub-topics are exactly one level deeper than their parent.
3. **Peer-parent heuristic** — if a numbered heading at level N (e.g. `#### 3. Collections`) is followed by same-level unnumbered headings (`#### Mappings`), the unnumbered ones are likely children — demote them to `#####`.

If any of these issues are detected, **do not proceed with HTML generation** until the heading levels are corrected.

## File Writing

When creating files with extensive special characters (backticks, quotes, braces, angle brackets), prefer bash heredocs with `<< 'ENDOFFILE'` to avoid JSON parsing failures in the write tool.

**Fallback procedure:** If the `write` tool fails with an "unterminated string" or JSON parsing error, rewrite the file using a bash heredoc (`<< 'ENDOFFILE'`).

## No Programmatic Generation

The LLM must generate all output files (HTML, CSS, JS, etc.) **directly** — one file at a time via `write` tool or bash heredoc. Do **not** write Python, shell, or other scripts that programmatically produce the output files. The LLM is the generator; do not delegate generation to runtime code.

## Reference URL Format

When including external reference URLs in documentation, list them as a numbered or bulleted section at the bottom of the file:

```markdown
## References
- [Title](url) — brief description of what the link covers
```

Verify each URL returns HTTP 200 before inclusion. Watch for non-obvious URL paths — some sites use paths like `/section/subsection-page-name/` rather than `/section/subsection/page-name/`.

## HTML Output Rules (per spec.md)

- All CSS and JS must be inline — zero external dependencies (spec.md §1.2 goal 1).
- `localStorage` theme key must be unique per document to avoid conflicts when multiple docs are open simultaneously. Pattern: `{filename-slug}-theme` (spec.md §5.1.2).
- Code blocks use `<pre><code class="language-xxx">` with client-side syntax highlighting via `applyHighlighting()` (spec.md §5.3).
- Dark / light theme via CSS custom properties + `.light-theme` class toggle (spec.md §5.1.1).
- TOC generated client-side by `buildTOC()` from h2–h4 headings (spec.md §5.2.1).
- Each h2 section should be wrapped in `<section id="...">` for scroll-spy anchoring; h3/h4 headings are not wrapped in their own sections (spec.md §4.4).
- Scroll-spy must also auto-scroll the TOC sidebar to keep the active link visible, using `element.scrollIntoView({ block: 'nearest' })` on the active TOC link (spec.md §5.2.2).
- Headings should have explicit `id` attributes; the JS `buildTOC()` auto-generates them if missing (spec.md §4.3.4).
- All headings may be pre-numbered; `buildTOC()` reads numbers from the DOM rather than re-numbering (spec.md §4.3.1).
- Copy buttons are injected client-side per `<pre>` element (spec.md §5.4).
- Inline `onclick` handlers should not be used — use `addEventListener` instead (spec.md §9).
- `aria-label` attributes required on nav sidebar, theme toggle, and menu toggle buttons (spec.md §5.10).

## Reference Implementation

The `yaml_tutorial.html` file serves as the reference implementation for the spec.md template. When in doubt about HTML structure, consult this file.

## References

- [CommonMark Specification](https://spec.commonmark.org/) — Standard Markdown specification.
- [GitHub Flavored Markdown Specification](https://github.github.com/gfm/) — GFM extensions reference.
- [Catppuccin Theme](https://github.com/catppuccin/catppuccin) — Color palette for the theme system.
