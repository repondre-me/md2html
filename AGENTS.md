# AGENTS — md2html Project Conventions & Edge Cases

## Branch Conventions
- `<topic>-tutorial` — markdown source files
- `<topic>-html` — generated HTML output files
- Before creating any files, verify the current branch matches the task. Create the appropriate branch from `test` (or `master`) first.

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
- All CSS and JS must be inline — zero external dependencies (spec.md §1.2 goal 1)
- `localStorage` theme key must be unique per document to avoid conflicts when multiple docs are open simultaneously. Pattern: `{filename-slug}-theme` (spec.md §4.1.2)
- Code blocks use `<pre><code class="language-xxx">` with client-side syntax highlighting via `applyHighlighting()` (spec.md §4.3)
- Dark/light theme via CSS custom properties + `.light-theme` class toggle (spec.md §4.1.1)
- TOC generated client-side by `buildTOC()` from h2–h4 headings (spec.md §4.2.1)
- Each h2 section should be wrapped in `<section id="...">` for scroll-spy anchoring; h3/h4 headings are not wrapped in their own sections (spec.md §3.4)
- Headings should have explicit `id` attributes; the JS `buildTOC()` auto-generates them if missing (spec.md §3.3.4)
- All headings may be pre-numbered; `buildTOC()` reads numbers from the DOM rather than re-numbering (spec.md §3.3.1)
- Copy buttons are injected client-side per `<pre>` element (spec.md §4.4)
- Inline `onclick` handlers should not be used — use `addEventListener` instead (spec.md §8)
- `aria-label` attributes required on nav sidebar, theme toggle, and menu toggle buttons (spec.md §4.10)

## Reference Implementation
The `yaml_tutorial.html` file serves as the reference implementation for the spec.md template. When in doubt about HTML structure, consult this file.
