# AGENTS — md2html Project Conventions & Edge Cases

## Branch Conventions
- `<topic>-tutorial` — markdown source files
- `<topic>-html` — generated HTML output files

## File Writing
When creating files with extensive special characters (backticks, quotes, braces, angle brackets), prefer bash heredocs with `<< 'ENDOFFILE'` to avoid JSON parsing failures in the write tool.

## Reference URL Verification
Before including external URLs in documentation, verify they are live (HTTP 200). Watch for non-obvious URL paths — some sites use paths like `/section/subsection-page-name/` rather than `/section/subsection/page-name/`.

## HTML Output Rules (per spec.md)
- All CSS and JS must be inline — zero external dependencies
- `localStorage` theme key must be unique per document to avoid conflicts when multiple docs are open simultaneously. Pattern: `{filename-slug}-theme`
- Code blocks use `<pre><code class="language-xxx">` with client-side syntax highlighting via `applyHighlighting()`
- Dark/light theme via CSS custom properties + `.light-theme` class toggle
- TOC generated client-side by `buildTOC()` from h2–h4 headings
- Each h2 section should be wrapped in `<section id="...">` for scroll-spy anchoring
- Headings should have explicit `id` attributes; the JS `buildTOC()` auto-generates them if missing
- All headings may be pre-numbered; `buildTOC()` strips and re-numbers them to ensure consistency with the TOC
- Copy buttons are injected client-side per `<pre>` element
