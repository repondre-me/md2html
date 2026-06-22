---
title: "md2html: Markdown to Self-Contained HTML Converter — Specification"
version: 1.0.0
date: 2026-06-22
status: Draft
theme: dark
tocDepth: 3
numberHeadings: true
---

# md2html: Markdown to Self-Contained HTML Converter — Specification

**Version:** 1.0.0  
**Status:** Draft  
**Date:** 2026-06-22

---

## 1. Introduction

### 1.1 Purpose

`md2html` is a tool that converts standard Markdown documents into **self-contained, single-file HTML documents** with rich client-side features. It is designed for technical documentation, tutorials, guides, and reference materials where readability, portability, and zero external dependencies at runtime are priorities.

### 1.2 Design Goals

| # | Goal | Rationale |
| --- | --- | --- |
| 1 | **Zero runtime dependencies** | The generated HTML must work when opened directly from disk or served by any static file server. No CDN links, no external CSS or JS. |
| 2 | **Single-file output** | Everything — HTML structure, CSS styles, and JavaScript — is contained in one `.html` file. Easy to share, email, or archive. |
| 3 | **Graceful degradation** | If JS is disabled, the document remains readable. The TOC, syntax highlighting, and interactivity enhance the experience but are not required for comprehension. |
| 4 | **Human-readable output** | The generated HTML is formatted with consistent indentation, making it debuggable and auditable. |
| 5 | **Extensibility** | The conversion pipeline is modular. Custom syntax highlighters, callout styles, and theme variants can be added without altering core logic. |

### 1.3 Terminology

| Term | Definition |
| --- | --- |
| **AST** | Abstract Syntax Tree — an intermediate representation of the parsed Markdown document. |
| **Fenced code block** | A code block delimited by triple backticks `` ``` `` with an optional language identifier. |
| **Callout** | A styled blockquote variant (info, warning, danger) indicated by a keyword marker. |
| **Scroll-spy** | JavaScript behavior that highlights the current section in the TOC as the user scrolls and auto-scrolls the sidebar to keep the active TOC link visible. |
| **Token** | A semantically classified fragment of source code during syntax highlighting (keyword, string, comment, etc.). |

---

## 2. CommonMark and GFM Compliance

### 2.1 Target Specification

This tool targets the latest **CommonMark** specification (<https://spec.commonmark.org/>) with select **GitHub Flavored Markdown** (GFM) extensions (<https://github.github.com/gfm/>).

### 2.2 Feature Support Matrix

| Feature | CommonMark | GFM | md2html |
| --- | --- | --- | --- |
| ATX headings | ✅ | ✅ | ✅ |
| Setext headings | ✅ | ✅ | ❌ |
| Fenced code blocks | ✅ | ✅ | ✅ |
| Indented code blocks | ✅ | ✅ | ❌ |
| Pipe tables | ❌ | ✅ | ✅ |
| Auto-links (angle-bracket URLs) | ❌ | ✅ | ✅ |
| Auto-links (www) | ❌ | ✅ | ❌ |
| Task lists (checkboxes) | ❌ | ✅ | ❌ |
| Strikethrough (`~~`) | ❌ | ✅ | ❌ |
| Emoji shortcodes (`:smile:`) | ❌ | ✅ | ❌ |
| Disallowed raw HTML filtering | ❌ | ✅ | ❌ |
| Footnotes | ❌ | ❌ | ❌ |
| Subscript / Superscript | ❌ | ❌ | ❌ |
| Heading ID generation | ❌ | ✅ | ✅ (custom algorithm) |
| YAML front matter | ❌ | ❌ | ✅ (custom extension) |
| Callout blocks (`[!INFO]`) | ❌ | ❌ | ✅ (custom extension) |
| Hard line breaks (trailing spaces / `\`) | ✅ | ✅ | ✅ |
| Soft line breaks | ✅ | ✅ | ✅ |
| Backslash escapes | ✅ | ✅ | ✅ |
| Raw HTML passthrough | ✅ | ✅ | ✅ |
| Inline code spans | ✅ | ✅ | ✅ |
| Images | ✅ | ✅ | ✅ |
| Links | ✅ | ✅ | ✅ |

### 2.3 CommonMark Features

All CommonMark core features are supported with these intentional exceptions:

- **Setext headings** — not supported; use ATX headings (`#` through `######`) instead.
- **Indented code blocks** — not supported; use fenced code blocks (`` ``` ``) instead.

### 2.4 GFM Extensions

**Supported:**

- **Pipe tables** — with optional column alignment via colons in the separator row.
- **Auto-links** — angle-bracket URLs (`<https://example.com>`) render as clickable links.

**Unsupported:**

- Task lists (checkboxes)
- Strikethrough (`~~text~~`)
- Emoji shortcodes (`:smile:`)
- `www.` auto-links
- Disallowed raw HTML filtering

### 2.5 Custom md2html Extensions

These extensions are not part of CommonMark or GFM but are provided by md2html:

| Extension | Syntax | Description |
| --- | --- | --- |
| **Callout blocks** | `[!INFO]`, `[!WARNING]`, `[!DANGER]` as first line of blockquote | Styled alert boxes with colored borders. See §5.5. |
| **YAML front matter** | `---` delimited block at document start | Document metadata (title, theme, options). See §3.2. |
| **Heading IDs** | `{#custom-id}` suffix on heading text | Explicit fragment identifiers. See §4.3.4. |
| **Section numbering** | Automatic multi-level counter | Numbers prepended to h2-h4 headings and TOC entries. See §5.6. |

---

## 3. Input Specification

### 3.1 Supported Markdown

#### 3.1.1 Headings

ATX headings (`#` through `######`) are supported. Setext headings are **not** supported.

The first `# heading` is treated as the **document title** and used for the HTML `<title>` and header bar. It is rendered in the header bar's `<h1>` and is **not** duplicated in the main content area. Any subsequent `# heading` is treated as `##` (h2) for numbering and TOC purposes. All subsequent headings (`##`, `###`, `####`) generate TOC entries and receive automatic section numbering.

#### 3.1.2 Fenced Code Blocks

Triple-backtick fenced code blocks with an optional language tag:

```markdown
```yaml
key: value
```
```

Language tags are case-insensitive and mapped to built-in syntax highlighters. Supported languages are listed in §7.

The language tag may be omitted for plain-text blocks.

#### 3.1.3 Tables

GFM pipe tables with optional alignment:

```markdown
| Left | Center | Right |
| --- | :---: | ---: |
| a | b | c |
```

Cells may contain inline formatting (bold, italic, code, links). Pipe characters inside cells must be escaped with `\|`.

#### 3.1.4 Blockquotes

Standard blockquote syntax using `>`.

Blockquotes whose **first line** begins with one of the following markers render as callout boxes:

| Marker | Callout Type |
| --- | --- |
| `[!INFO]` | Info (blue) |
| `[!WARNING]` | Warning (yellow) |
| `[!DANGER]` | Danger (red) |

The marker line is consumed and not rendered in the output.

#### 3.1.5 Lists

Unordered lists (`-`, `+`, `*`) and ordered lists (`1.`, `2.`, etc.) are supported. Nested lists are supported with appropriate indentation (2+ spaces per nesting level per CommonMark).

#### 3.1.6 Horizontal Rules

A line consisting of three or more `-` characters (optionally separated by spaces) on its own line renders as `<hr>`. Must be preceded by a blank line to avoid ambiguity with setext heading underlines (per CommonMark spec).

#### 3.1.7 Inline Formatting

- `**bold**` or `__bold__`
- `*italic*` or `_italic_`
- `` `code` ``
- `[text](url)` links
- `![alt](src)` images

#### 3.1.8 Raw HTML Passthrough

Raw HTML elements in the Markdown source are preserved in the output. This allows authors to inject custom elements, but should be used sparingly.

### 3.2 YAML Front Matter (Optional)

Documents may begin with a YAML front matter block delimited by `---`:

```yaml
---
title: My Document
theme: dark
tocDepth: 3
numberHeadings: true
customCSS: |
  .my-class { color: red; }
---
```

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `title` | string | (first h1) | Document title |
| `theme` | `"dark"` / `"light"` | `"dark"` | Default theme |
| `tocDepth` | `2` / `3` / `4` | `3` | Maximum heading level in TOC |
| `numberHeadings` | boolean | `true` | Auto-number headings |
| `copyButtons` | boolean | `true` | Show copy buttons on code blocks |
| `customCSS` | string | `""` | Additional CSS injected into `<style>` |
| `customJS` | string | `""` | Additional JS appended to `<script>` |

Note: the `---` delimiters used for YAML front matter are **not** thematic breaks. The parser must distinguish document-start `---` (front matter) from mid-document `---` (horizontal rule). Per CommonMark, a `---` that appears immediately after the document start (before any other block-level content) is treated as a potential front matter delimiter by compatible parsers, and falls back to a thematic break if no valid YAML follows.

---

## 4. Architecture and Pipeline

### 4.1 Overview

The conversion proceeds through four sequential stages:

```
 Source Markdown
      │
      ▼
 ┌──────────┐
 │  PARSER  │  Stage 1: Tokenize and build AST
 └────┬─────┘
      │
      ▼
 ┌──────────────┐
 │  TRANSFORM   │  Stage 2: Annotate and restructure the AST
 │              │    — Number headings
 │              │    — Build TOC tree
 │              │    — Detect callouts
 │              │    — Resolve front matter
 └──────┬───────┘
        │
        ▼
 ┌────────────┐
 │  RENDERER  │  Stage 3: Walk AST → HTML string
 │            │    — Highlight code blocks
 │            │    — Render tables
 │            │    — Render callouts
 │            │    — Render TOC
 └─────┬──────┘
       │
       ▼
 ┌──────────────┐
 │  ASSEMBLER   │  Stage 4: Inject into HTML template
 │              │    — Insert CSS
 │              │    — Insert JS
 │              │    — Insert body content
 │              │    — Write output file
 └──────────────┘
```

### 4.2 Stage 1 — Parser

**Input:** Raw Markdown string  
**Output:** An abstract syntax tree (AST)

The parser tokenizes the Markdown and produces a tree of node objects. Each node has a `type` and relevant properties.

**Node types:**

| Type | Properties | Description |
| --- | --- | --- |
| `document` | `children` | Root node |
| `heading` | `level` (1-6), `text`, `id` | Section heading |
| `paragraph` | `children` (inline) | Text paragraph |
| `code_block` | `language`, `code` | Fenced code block |
| `table` | `headers`, `rows`, `alignments` | Pipe table |
| `blockquote` | `children`, `callout` (optional) | Blockquote |
| `list` | `ordered` (bool), `items` | List container |
| `list_item` | `children` | List item |
| `hr` | — | Horizontal rule |
| `text` | `value` | Plain text (inline) |
| `bold` | `children` | Bold formatting (inline) |
| `italic` | `children` | Italic formatting (inline) |
| `code` | `value` | Inline code (inline) |
| `link` | `href`, `text` | Hyperlink (inline) |
| `image` | `src`, `alt` | Image (inline) |

### 4.3 Stage 2 — Transformer

**Input:** Raw AST  
**Output:** Annotated AST

The transformer walks the AST and applies the following transforms.

#### 4.3.1 Section Numbering

A three-level counter `[h2, h3, h4]` is maintained. As each heading is encountered:

1. Increment its level's counter.
2. Reset all deeper counters to 0.
3. Store the computed number (e.g. `2.1.3`) on the heading node.

If the heading's raw text (from the Markdown source) already begins with a number pattern (e.g. `## 1. Getting Started`), that prefix is stripped before the computed number is prepended during Stage 3. This prevents double-numbering from manually numbered source headings.

The computed number is rendered into the heading text during Stage 3 (§5.6). The client-side `buildTOC()` function does not manipulate heading numbers; it reads the already-correct numbers from the rendered DOM.

#### 4.3.2 TOC Construction

The transformer builds a TOC tree from all `heading` nodes at levels `h2` through `h4`. Each TOC entry stores:

- `label` — heading text (without number prefix)
- `number` — computed section number
- `href` — `#heading-id`
- `children` — sub-entries for deeper heading levels

The TOC tree is attached to the root document node.

#### 4.3.3 Callout Detection

For each `blockquote` node, the first paragraph's first text child is checked against the callout markers. If matched, the marker is removed from the text and the `callout` property is set on the blockquote node.

#### 4.3.4 ID Generation

Each heading is assigned an `id` attribute following this priority:

1. Explicit `{#custom-id}` suffix on the heading
2. Auto-generated from the heading text:
   - Lowercased
   - Non-alphanumeric characters replaced with hyphens
   - Leading/trailing hyphens stripped
   - Collapsed consecutive hyphens

### 4.4 Stage 3 — Renderer

**Input:** Annotated AST  
**Output:** HTML strings (body content + TOC)

The renderer walks the annotated AST depth-first and produces two HTML strings:

1. **`bodyHtml`** — the main content area (sections, code blocks, tables, etc.)
2. **`tocHtml`** — the sidebar navigation tree (nested `<ul>` / `<li>` elements)

Each `h2` section and its descendants must be wrapped in a `<section>` element with an `id` attribute matching the heading's auto-generated or explicit ID. The `<h2>` heading inside the section should also carry the same `id` (matching the section's `id`), ensuring browser fragment links target the heading directly. Nested `h3` / `h4` headings within an `h2` section are not wrapped in their own `<section>` elements — the `h2` `<section>` serves as the scroll-spy anchor boundary.

#### 4.4.1 Syntax Highlighting

When a `code_block` node has a recognized language, its content is passed through a language-specific highlighter that produces tokenized HTML. See §7 for the token specification.

For unrecognized or missing languages, the code is HTML-escaped and wrapped in `<pre><code>` without highlighting.

#### 4.4.2 Code Copy Buttons

JavaScript (see §5.4) injects a "Copy" button into each `<pre>` element at runtime. The renderer does **not** add these buttons in the HTML — they are added client-side.

#### 4.4.3 Code Blocks Inside Lists

When a fenced code block appears inside a list item, it is rendered as a standard `<pre><code>` block. The code block's left margin should align with the list item's text content (not the list marker). The renderer should not apply list-item padding or indentation to the code block beyond what the `<pre>` element's default styling provides.

### 4.5 Stage 4 — Assembler

**Input:** `bodyHtml`, `tocHtml`, front matter metadata  
**Output:** Complete HTML file

The assembler replaces placeholders in a template:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{title}}</title>
  <style>
    /* All CSS from §5.1 */
    {{customCSS}}
  </style>
</head>
<body>
  <header id="header">
    <h1>{{title}}</h1>
    <div id="header-actions">
      <button id="theme-toggle">Light/Dark</button>
      <button id="menu-toggle">☰</button>
    </div>
  </header>
  <nav id="sidebar">
    <ul id="toc-list">{{tocHtml}}</ul>
  </nav>
  <main id="content">{{bodyHtml}}</main>
  <script>
    /* All JavaScript from §5 */
    {{customJS}}
  </script>
</body>
</html>
```

---

## 5. Output Feature Specifications

### 5.1 Theme System

#### 5.1.1 CSS Custom Properties

Two sets of CSS custom properties are defined under `:root` (dark theme) and `body.light-theme` (light theme):

| Variable | Dark Value | Light Value | Purpose |
| --- | --- | --- | --- |
| `--base` | `#1e1e2e` | `#eff1f5` | Page background |
| `--mantle` | `#181825` | `#e6e9ef` | Sidebar background, table header |
| `--crust` | `#11111b` | `#dce0e8` | Header background, code block |
| `--surface0` | `#313244` | `#ccd0da` | Borders, button bg |
| `--surface1` | `#45475a` | `#bcc0cc` | Hover states |
| `--text` | `#cdd6f4` | `#4c4f69` | Body text |
| `--subtext0` | `#a6adc8` | `#6c6f85` | Muted text (TOC links) |
| `--subtext1` | `#bac2de` | `#5c5f77` | Blockquote text |
| `--blue` | `#89b4fa` | `#1e66f5` | Links, h2, active TOC |
| `--mauve` | `#cba6f7` | `#8839ef` | h3 headings |
| `--green` | `#a6e3a1` | `#40a02b` | Success indicators |
| `--yellow` | `#f9e2af` | `#df8e1d` | Warning callouts |
| `--red` | `#f38ba8` | `#d20f39` | Danger callouts |
| `--teal` | `#94e2d5` | `#179299` | h4 headings, anchor tags |
| `--overlay0` | `#6c7086` | `#9ca0b0` | Comments, null values |

#### 5.1.2 User Preference Persistence

The theme toggle button calls `toggleTheme()` which:

1. Toggles `light-theme` class on `<body>`
2. Updates button text ("Light" ↔ "Dark")
3. Persists choice in `localStorage` keyed as `md2html-theme`

Implementations generating multiple standalone documents should use unique keys per document, e.g. `{filename-slug}-theme`, to avoid theme conflicts when several documents are open simultaneously.

On page load, any saved preference is applied before rendering (`<script>` runs at end of `<body>` to avoid flash).

#### 5.1.3 `prefers-color-scheme`

If no saved preference exists, the system respects the user's OS-level `prefers-color-scheme` media query as the initial default.

### 5.2 Table of Contents

#### 5.2.1 Generation

The TOC is built from `h2`-`h4` heading nodes during Stage 2. It is rendered as a nested unordered list in the sidebar `<nav>`:

```html
<ul id="toc-list">
  <li class="toc-h2">
    <a href="#getting-started">
      <span class="toc-number">1</span> What Is YAML
    </a>
    <ul>
      <li class="toc-h3">
        <a href="#basics">
          <span class="toc-number">1.1</span> The Basics
        </a>
      </li>
    </ul>
  </li>
</ul>
```

#### 5.2.2 Scroll-spy Active Tracking

JavaScript monitors the `scroll` event and determines which heading is currently at the top of the viewport (using `offsetTop` with a 120px offset to account for the fixed header). The corresponding TOC link receives the `active` class:

```css
#sidebar a.active {
  color: var(--blue);
  border-left-color: var(--blue);
  background: rgba(137, 180, 250, 0.08);
}
```

The active link is computed by iterating all `<section>` elements in reverse document order and selecting the first one whose `offsetTop` ≤ `scrollY + 120`.

When the active link is determined, the TOC sidebar must also auto-scroll to keep the active entry visible. This is done by calling `element.scrollIntoView({ block: 'nearest' })` on the active link, which scrolls the nearest scrollable ancestor (the `#sidebar` container) only when the element is outside its visible bounds. This avoids disrupting any manual sidebar scrolling the user may be performing.

### 5.3 Syntax Highlighting

#### 5.3.1 Supported Languages

| Language | Tags | Highlighter |
| --- | --- | --- |
| YAML | `yaml`, `yml` | `highlightYAML` |
| Python | `python`, `py` | `highlightPython` |
| JavaScript | `javascript`, `js`, `node` | `highlightJS` |
| Go | `go`, `golang` | `highlightGo` |
| JSON | `json` | `highlightJSON` |
| TOML | `toml` | `highlightTOML` |
| Bash | `bash`, `sh`, `shell`, `zsh` | `highlightBash` |

#### 5.3.2 Token Types and CSS Classes

All highlighters emit HTML with the following token classes:

| Token | CSS Class | Applies To |
| --- | --- | --- |
| Key | `hl-key` | YAML keys, JSON keys, TOML section headers |
| String | `hl-str` | Quoted strings (single, double, template) |
| Number | `hl-num` | Integers, floats |
| Boolean | `hl-bool` | `true`, `false`, `yes`, `no` |
| Null | `hl-null` | `null`, `~`, `None`, `nil` |
| Comment | `hl-comment` | Line comments (`#`, `//`) |
| Anchor | `hl-anchor` | YAML anchors (`&name`) |
| Alias | `hl-alias` | YAML aliases (`*name`) |
| Indicator | `hl-indicator` | YAML list dashes, block scalar pipes |
| Punctuation | `hl-punctuation` | Colons, brackets, braces, commas |
| Keyword | `hl-keyword` | Language keywords (`import`, `def`, `if`, `return`) |
| Builtin | `hl-builtin` | Built-in names (`yaml`, `json`, `print`) |
| Operator | `hl-operator` | Operators (`=`, `==`, `+`, `-`) |
| Function | `hl-function` | Function names |
| Variable | `hl-variable` | Shell variables (`$HOME`), template vars |
| Tag | `hl-tag` | YAML tags (`!something`) |

#### 5.3.3 Implementation Notes

- Highlighters operate line-by-line on the raw text.
- Comments are detected and separated from the body before other tokenization to prevent false matches.
- All text is HTML-escaped before tokenization to prevent XSS.
- Tokenization uses regular expressions applied in a specific priority order (literal matches before patterns, specific patterns before general ones).

### 5.4 Code Copy Buttons

At runtime (client-side JavaScript), for each `<pre>` element:

1. A `<button class="copy-btn">Copy</button>` is appended.
2. On click, `navigator.clipboard.writeText()` is called with the `<code>` element's `textContent`.
3. Button shows "Copied!" feedback for 2 seconds.
4. The button is hidden until the user hovers over the `<pre>` block (opacity transition).

### 5.5 Callouts

Callouts are rendered as `<div>` elements with appropriate classes:

```html
<div class="callout callout-info">
  <strong>Info header</strong> Body text here.
</div>
```

Available variants:

| Variant | CSS Class | Marker | Left Border Color |
| --- | --- | --- | --- |
| Info | `callout-info` | `[!INFO]` | `--blue` |
| Warning | `callout-warning` | `[!WARNING]` | `--yellow` |
| Danger | `callout-danger` | `[!DANGER]` | `--red` |

Each variant sets a semi-transparent background and a 4px left border in the corresponding color.

### 5.6 Section Numbering

A multi-level counter is computed during Stage 2:

- `h2` → top-level (`1`, `2`, `3`, ...)
- `h3` → second-level (`1.1`, `1.2`, `2.1`, ...)
- `h4` → third-level (`1.1.1`, `1.2.1`, `2.1.1`, ...)

Both the heading text and the TOC entry display the number. The number is prepended to the rendered heading text during Stage 3.

### 5.7 Responsive Layout

| Breakpoint | Behavior |
| --- | --- |
| **≥768px** | Fixed header (60px), fixed left sidebar (260px), content area with left margin |
| **<768px** | Fixed header, sidebar hidden off-screen with `transform: translateX(-100%)`, hamburger menu button visible in header, sidebar slides in when `.open` class is toggled |

At mobile widths, clicking outside the sidebar (on the content area) dismisses it via a document-level click handler.

### 5.8 Print Styles

When printed:

- Sidebar, header, copy buttons, theme toggle, and menu toggle are hidden (`display: none`)
- Content area margin-left is removed
- Colors are overridden to a white/black/gray palette
- Backgrounds are removed (`print-color-adjust: exact` is not set, so browsers default to saving ink)

### 5.9 Single-File Output

The generated HTML contains everything:

- **CSS:** All styles are in a single `<style>` block in `<head>`.
- **JavaScript:** All runtime behavior is in a single `<script>` block at the end of `<body>`.
- **Fonts:** Uses system font stacks (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` for UI, `"SF Mono", "Fira Code", Consolas, monospace` for code). No font files are embedded.
- **Icons:** Unicode characters only (☰ for menu, no icon fonts or SVGs unless provided in custom CSS).

### 5.10 Accessibility

The generated HTML should include the following accessibility attributes:

| Element | Attribute | Value |
| --- | --- | --- |
| `<nav id="sidebar">` | `aria-label` | `"Table of Contents"` |
| `<button id="menu-toggle">` | `aria-label` | `"Toggle navigation"` |
| `<button id="theme-toggle">` | `aria-label` | `"Toggle dark/light theme"` |
| `<th>` (table headers) | `scope` | `"col"` (column headers) or `"row"` (row headers) |
| `<img>` | `alt` | Preserved verbatim from Markdown source; empty `alt=""` if no alt text |

The theme toggle button toggles between "Light" and "Dark" text labels. The `aria-label` remains constant as it describes the button's function, not its current state.

---

## 6. Configuration

### 6.1 CLI Interface (Reference)

```
md2html [options] <input.md> [output.html]
```

| Flag | Default | Description |
| --- | --- | --- |
| `--title` | (from front matter or h1) | Document title |
| `--theme` | `dark` | Default theme (`dark`, `light`) |
| `--toc-depth` | `3` | Max TOC heading level (`2`, `3`, `4`) |
| `--no-number` | `false` | Disable heading numbering |
| `--no-copy` | `false` | Disable copy buttons |
| `--custom-css` | `""` | Path to additional CSS file |
| `--custom-js` | `""` | Path to additional JS file |
| `--watch` | `false` | Watch input file for changes and regenerate |

### 6.2 API Interface (Reference)

```python
def convert(markdown: str, **options) -> str:
    """Convert Markdown to self-contained HTML."""

def convert_file(input_path: str, output_path: str = None, **options) -> str:
    """Read, convert, and optionally write to file."""
```

Options dict mirrors the CLI flags (using `snake_case`).

---

## 7. Syntax Highlighting Reference

### 7.1 YAML Highlighter (`highlightYAML`)

Lines are processed in order:

1. **Comment separation:** Split on ` #` — everything after is comment
2. **Block scalar indicator:** `|`, `>`, `|+`, `|-`, `>+`, `>-` after indentation
3. **Anchors:** `&word` tagged as `hl-anchor`
4. **Aliases:** `*word` tagged as `hl-alias`
5. **Merge key:** `<<:` tagged as `hl-keyword`
6. **Key-value pair:** Leading `key: value` — key gets `hl-key`, colon gets `hl-punctuation`, value goes through value highlighter
7. **List items:** Leading `- ` gets `hl-indicator`, remainder goes through value highlighter
8. **Flow brackets:** `{}` and `[]` get `hl-punctuation`
9. **Value patterns (in order):**
   - `null` / `~` → `hl-null`
   - `true` / `false` / `yes` / `no` / `on` / `off` → `hl-bool`
   - Number (int or float) → `hl-num`
   - Quoted string → `hl-str`
   - Plain string → `hl-str`

### 7.2 Python Highlighter (`highlightPython`)

- Keywords: `import from def class with open as for in if else elif return print try except raise while break continue and or not is None True False`
- Builtins: `yaml json`
- Strings: single, double, triple-quoted (both `'` and `"`)
- Comments: `#` line comments

### 7.3 JavaScript Highlighter (`highlightJS`)

- Keywords: `const let var function return if else for while import require from async await new try catch throw true false null undefined`
- Strings: single, double, backtick
- Comments: `//` line comments

### 7.4 Go Highlighter (`highlightGo`)

- Keywords: `import package func var type struct interface map string int bool error nil true false if else for range return err`
- Strings: double-quoted, backtick raw strings
- Comments: `//` line comments

### 7.5 JSON Highlighter (`highlightJSON`)

- Keys: `"key":` pattern → key gets `hl-key`, colon gets `hl-punctuation`
- String values: `: "value"` → value gets `hl-str`
- Number values: `: 42` → value gets `hl-num`
- Boolean / null: `: true`, `: false`, `: null` → `hl-bool`
- Brackets / braces: `{}` `[]` → `hl-punctuation`

### 7.6 TOML Highlighter (`highlightTOML`)

- Section headers: `[section]` → `hl-key`
- Key-value pairs: `key = value` — key gets `hl-key`, `=` gets `hl-punctuation`
- Value types follow same pattern as YAML / JSON
- Comments: `#` line comments

### 7.7 Bash Highlighter (`highlightBash`)

- Comments: `#` line comments
- Variables: `$WORD` or `${WORD}` → `hl-variable`
- Backtick commands: `` `cmd` `` → `hl-string`

---

## 8. Error Handling and Edge Cases

### 8.1 Malformed Input

| Condition | Behavior |
| --- | --- |
| Empty file | Produces minimal valid HTML with empty body |
| Unclosed fenced code block | Code is highlighted from start to end of file |
| Missing front matter closing `---` | Front matter parsed until end of file; invalid YAML is silently ignored |
| Unclosed HTML entity in source | Entity is passed through as-is |
| Invalid UTF-8 | Characters are replaced with U+FFFD replacement character |
| Extremely deep heading nesting | All headings are rendered; TOC generation is limited to `tocDepth` (max 4) |
| Pipe table with misaligned columns | Table is rendered as-is; missing cells become empty |
| Ambiguous `---` after paragraph | Per CommonMark, treated as setext heading underline unless preceded by a blank line; md2html follows the CommonMark spec |

### 8.2 Runtime (Client-side JS)

| Condition | Behavior |
| --- | --- |
| `localStorage` unavailable (private browsing) | Theme preference persists for session only; no error thrown |
| `navigator.clipboard` unavailable (insecure context) | Copy button does nothing silently |
| DOM elements missing (partial render) | Operations bail early with null-checks; no runtime errors |
| Very large document (>10k headings) | Scroll-spy uses throttled scroll handler (`requestAnimationFrame`) |

### 8.3 Performance Considerations

- Syntax highlighting runs at build time (not in the browser), so code complexity does not affect page load.
- Scroll-spy uses a single scroll listener with `{ passive: true }`.
- The TOC is built once; no dynamic re-rendering occurs after page load.

### 8.4 Content Authoring Guidelines

#### 8.4.1 External URL Verification

All external reference URLs included in the Markdown source should be verified as reachable (HTTP 200) before publication. URL paths may differ from expected locations — for example, some sites place documentation at `/section/page-name/` rather than `/section/sub-section/page-name/`. Automated link checking is recommended as part of the build pipeline.

#### 8.4.2 Security Considerations

While the renderer HTML-escapes code block content before tokenization (§5.3.3), raw HTML passthrough (§3.1.8) allows arbitrary HTML elements. Authors should not source content from untrusted origins. The clipboard API copy mechanism (§5.4) falls back silently when `navigator.clipboard` is unavailable (e.g. insecure HTTP contexts).

---

## 9. Output File Structure

Annotated skeleton of the generated HTML:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <!-- Metadata -->
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Document Title</title>

  <!-- Styles (embedded; no external sheets) -->
  <style>
    /* CSS custom properties (theme) */
    :root { /* dark theme variables */ }
    body.light-theme { /* light theme variables */ }

    /* Reset and base */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }

    /* Layout: header, sidebar, content */
    #header { ... }
    #sidebar { ... }
    #content { ... }

    /* Typography */
    h2, h3, h4 { ... }
    p, a, strong, em { ... }

    /* Blockquotes and callouts */
    blockquote { ... }
    .callout { ... }
    .callout-info { ... }
    .callout-warning { ... }
    .callout-danger { ... }

    /* Code blocks */
    pre { ... }
    code { ... }
    .copy-btn { ... }

    /* Syntax highlighting tokens */
    .hl-key { ... }
    .hl-str { ... }
    .hl-num { ... }
    .hl-bool { ... }
    .hl-null { ... }
    /* ... etc */

    /* Tables */
    table { ... }
    th, td { ... }

    /* Lists */
    ul, ol { ... }
    li { ... }

    /* Horizontal rule */
    hr { ... }

    /* Mobile responsive */
    @media (max-width: 768px) { ... }

    /* Print */
    @media print { ... }

    /* Custom CSS (from front matter) */
  </style>
</head>
<body>

  <!-- Header bar -->
  <header id="header">
    <h1>Document Title</h1>
    <div id="header-actions">
      <button id="theme-toggle" aria-label="Toggle dark/light theme">Light</button>
      <button id="menu-toggle" aria-label="Toggle navigation">☰</button>
    </div>
  </header>

  <!-- Sidebar navigation -->
  <nav id="sidebar" aria-label="Table of Contents">
    <ul id="toc-list">
      <!-- TOC entries generated from headings -->
    </ul>
  </nav>

  <!-- Main content -->
  <main id="content">
    <!-- Sections, paragraphs, code blocks, tables, etc. -->
  </main>

  <!-- JavaScript (embedded; no external scripts) -->
  <script>
    // Theme toggle
    (function() { /* restore saved theme */ })();
    document.getElementById('theme-toggle').addEventListener('click', toggleTheme);
    function toggleTheme() { /* toggle + persist */ }

    // Mobile menu toggle
    document.getElementById('menu-toggle').addEventListener('click', toggleMenu);
    function toggleMenu() { /* show/hide sidebar */ }
    document.addEventListener('click', function(e) { /* dismiss sidebar on outside click */ });

    // Build TOC (if JS-based numbering is used)
    function buildTOC() { /* number headings + render TOC */ }

    // Active TOC tracking
    (function() { /* scroll-spy */ })();

    // Syntax highlighting
    function highlightYAML(code) { ... }
    function highlightPython(code) { ... }
    function highlightJS(code) { ... }
    function highlightGo(code) { ... }
    function highlightJSON(code) { ... }
    function highlightTOML(code) { ... }
    function highlightBash(code) { ... }
    function escapeHtml(str) { ... }
    function applyHighlighting() { ... }

    // Copy buttons
    document.querySelectorAll('pre').forEach(function(pre) { ... });

    // Custom JS (from front matter)
  </script>
</body>
</html>
```

---

## 10. Example Walkthrough

### 10.1 Input

```markdown
# My Guide

## Getting Started

### Installation

Run the following:

```bash
npm install my-tool
```

### Configuration

[!INFO]
This section covers configuration.

Create a `config.yaml`:

```yaml
server:
  port: 8080
```

## Advanced

### Optimization Tips

| Technique | Benefit |
| --- | --- |
| Caching | Faster loads |
| Minification | Smaller bundles |

---

*End of guide.*
```

### 10.2 Pipeline Flow

**Stage 1 (Parser):** Produces AST with nodes: `document` → `heading(h1)`, `heading(h2)`, `heading(h3)`, `paragraph`, `code_block(bash)`, `heading(h3)`, `blockquote(callout=info)`, `paragraph`, `code_block(yaml)`, `heading(h2)`, `heading(h3)`, `table`, `hr`, `paragraph`.

**Stage 2 (Transformer):**

- h1 "My Guide" → document title (not numbered, not in TOC)
- h2 "Getting Started" → numbered `1`
- h3 "Installation" → numbered `1.1`
- h3 "Configuration" → numbered `1.2`, blockquote marked as info callout
- h2 "Advanced" → numbered `2`
- h3 "Optimization Tips" → numbered `2.1`

**Stage 3 (Renderer):** Each node emits its HTML. Code blocks are syntax-highlighted. TOC tree is rendered with numbering.

**Stage 4 (Assembler):** Title "My Guide" inserted into `<title>` and `<h1>`. Body HTML placed in `<main>`. TOC HTML placed in `<nav id="sidebar">`. CSS and JS templates inlined.

### 10.3 Generated HTML (Key Sections)

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>My Guide</title>
  <style>/* ... all CSS ... */</style>
</head>
<body>
  <header id="header"><h1>My Guide</h1>...</header>
  <nav id="sidebar">
    <ul id="toc-list">
      <li class="toc-h2"><a href="#getting-started"><span class="toc-number">1</span> Getting Started</a>
        <ul>
          <li class="toc-h3"><a href="#installation"><span class="toc-number">1.1</span> Installation</a></li>
          <li class="toc-h3"><a href="#configuration"><span class="toc-number">1.2</span> Configuration</a></li>
        </ul>
      </li>
      <li class="toc-h2"><a href="#advanced"><span class="toc-number">2</span> Advanced</a>
        <ul>
          <li class="toc-h3"><a href="#optimization-tips"><span class="toc-number">2.1</span> Optimization Tips</a></li>
        </ul>
      </li>
    </ul>
  </nav>
  <main id="content">
    <section id="getting-started">
      <h2 id="getting-started">1. Getting Started</h2>
      <h3 id="installation">1.1. Installation</h3>
      <p>Run the following:</p>
      <pre><code class="language-bash">npm install my-tool</code></pre>
      <h3 id="configuration">1.2. Configuration</h3>
      <div class="callout callout-info">
        <strong>Info</strong> This section covers configuration.
      </div>
      <p>Create a <code>config.yaml</code>:</p>
      <pre><code class="language-yaml"><span class="hl-key">server</span>:
  <span class="hl-key">port</span>: <span class="hl-num">8080</span></code></pre>
    </section>
    <section id="advanced">
      <h2 id="advanced">2. Advanced</h2>
      <h3 id="optimization-tips">2.1. Optimization Tips</h3>
      <table>
        <thead><tr><th>Technique</th><th>Benefit</th></tr></thead>
        <tbody>
          <tr><td>Caching</td><td>Faster loads</td></tr>
          <tr><td>Minification</td><td>Smaller bundles</td></tr>
        </tbody>
      </table>
    </section>
    <hr>
    <p><em>End of guide.</em></p>
  </main>
  <script>
    /* Theme toggle, TOC build, scroll-spy, syntax highlighting, copy buttons */
  </script>
</body>
</html>
```

---

## 11. Migration and Compatibility

### 11.1 From Standard Markdown Processors

| Feature | CommonMark | GFM | md2html |
| --- | --- | --- | --- |
| ATX headings | ✅ | ✅ | ✅ |
| Setext headings | ✅ | ✅ | ❌ |
| Fenced code blocks | ✅ | ✅ | ✅ |
| Indented code blocks | ✅ | ✅ | ❌ |
| Pipe tables | ❌ | ✅ | ✅ |
| Task lists (checkboxes) | ❌ | ✅ | ❌ |
| Strikethrough (`~~`) | ❌ | ✅ | ❌ |
| Auto-links (angle-bracket) | ❌ | ✅ | ✅ |
| Auto-links (www) | ❌ | ✅ | ❌ |
| Emoji shortcodes (`:smile:`) | ❌ | ✅ | ❌ |
| Footnotes | ❌ | ❌ | ❌ |
| Subscript / Superscript | ❌ | ❌ | ❌ |
| Heading ID generation | ❌ | ✅ | ✅ (custom) |
| YAML front matter | ❌ | ❌ | ✅ (custom) |
| Callout markers (`[!INFO]`) | ❌ | ❌ | ✅ (custom) |

### 11.2 Browser Support

- **Desktop:** Chrome 90+, Firefox 90+, Safari 15+, Edge 90+
- **Mobile:** iOS Safari 15+, Android Chrome 90+
- Requires: `localStorage`, `navigator.clipboard`, `Promise`, `classList`, CSS Custom Properties, CSS `var()`

---

## 12. Output Validation

Generated HTML output should be verified against the following criteria:

| Check | Method |
| --- | --- |
| **Valid HTML** | Parse with a standards-compliant parser; fix any structural errors |
| **Theme toggle** | Toggle dark/light; verify CSS custom properties swap correctly |
| **Mobile layout** | Test at viewport width <768px; sidebar hides off-screen, hamburger button appears |
| **Print layout** | Print preview; sidebar, header bar, copy buttons, and toggle buttons must be hidden |
| **Scroll-spy** | Scroll through the document; verify the active TOC link updates to match the current section |
| **Copy button** | Click a code block's copy button; verify "Copied!" feedback appears and clipboard content matches the code block |
| **No-JS degradation** | Disable JavaScript; verify the document remains fully readable, all content is visible, and no empty containers remain |
| **External links** | Verify all reference URLs return HTTP 200; flag any that redirect or return errors |

---

## 13. Input Markdown Validation

Source Markdown files should be validated before conversion to catch issues that produce degraded HTML output. Validation checks for CommonMark and GFM compliance, structural integrity, and front matter correctness.

### 13.1 Validation Pipeline

Validation uses two parsers:

| Layer | Tool | Scope |
| --- | --- | --- |
| CommonMark | `commonmark.Parser` | Core Markdown syntax: headings, lists, code spans, blockquotes, thematic breaks |
| GFM + front matter | `markdown-it-py` + `front_matter_plugin` | GFM tables, fenced code blocks, autolinks, YAML front matter |

Each file is parsed through both layers. The GFM parser also detects:

- **`parse_error` tokens** — malformed syntax the parser could not reconcile
- **`code_block` tokens** (indented code blocks) — flagged as warnings; authors should use fenced code blocks instead
- **Table balance** — mismatched `tr_open` / `tr_close`, `th_open` / `th_close`, or `td_open` / `td_close` indicate malformed tables
- **YAML front matter** — validated with `yaml.safe_load()` if PyYAML is available

Output from these two parsers may also be passed through a **heading context analysis** (see §13.6) that checks heading hierarchy for structural issues.

### 13.2 Pass / Fail Criteria

| Tier | Criteria | Exit Code |
| --- | --- | --- |
| **PASS** | Zero parse errors, zero indented code blocks, all tables balanced, front matter valid (if present), heading context clean (if checked) | `0` |
| **WARN** | No hard errors, but indented code blocks, empty front matter blocks, or heading context issues exist | `1` |
| **FAIL** | Parse errors, unbalanced tables, invalid YAML, or parser crashes | `2` |

A WARN file still produces valid HTML, but the indented code blocks may not render as intended. A FAIL file should be corrected before conversion.

### 13.3 Usage

Install the required packages:

```bash
pip install commonmark markdown-it-py mdit-py-plugins linkify-it-py pyyaml
```

Validate specific files:

```bash
python3 tools/validate_md.py spec.md agent.md
```

Auto-discover all `*.md` files in the repo root:

```bash
python3 tools/validate_md.py
```

Machine-readable output (for CI):

```bash
python3 tools/validate_md.py --ci
```

### 13.4 Makefile Integration

A `Makefile` at the repo root provides two targets:

```makefile
validate       # human-readable output for all *.md files
validate-ci    # machine-readable output for CI pipelines
```

Run with:

```bash
make validate
make validate-ci
```

### 13.5 CI Integration

A GitHub Actions workflow (`.github/workflows/validate.yml`) runs on every push and pull request that touches `*.md`, `tools/validate_md.py`, or `Makefile`. The workflow installs dependencies and runs `make validate-ci`. A non-zero exit code causes the workflow to fail, preventing non-compliant Markdown from being merged.

### 13.6 Heading Context Validation

Heading levels must form a **proper tree hierarchy** — each child heading should be exactly one level deeper than its parent. Violations produce a **WARN** (the document remains readable but the TOC and numbering may not reflect the intended structure).

#### 13.6.1 Checks

| Check | Rule | Example Violation |
| --- | --- | --- |
| **No level skips** | A heading must not increase in level by more than 1. | `## Section` → `#### Sub-section` (skip `###`) |
| **No orphan children** | Every `h5` (or deeper) must have an ancestor at `h4` (or higher) above it. | `##### Orphan` with no preceding `####` within scope |
| **Proper tree close** | If heading level N+1 appears, level N must reappear before an equal-or-higher heading. | `#### A` → `##### B` → `##### C` → `### D` (B and C are children of A, but D jumps in without A closing — structurally fine if intentional, flagged for review) |

#### 13.6.2 Peer-Parent Heuristic

When a **numbered heading** at level N (e.g. `#### 3. Collections`) is immediately followed by **unnumbered headings at the same level N** (e.g. `#### Mappings`), the unnumbered headings are likely **semantic children** of the numbered parent. They should be demoted to level N+1 (`##### Mappings`) so the TOC hierarchy matches the intended structure.

This heuristic applies to any heading that introduces a category (numbered or topic-introducing text) with subsequent same-level peers that read as sub-topics.

#### 13.6.3 Manual Review

The heading context analysis flags potential issues but cannot fully understand document semantics. Always perform a manual review of the heading tree by reading the generated HTML's TOC sidebar. If a heading appears at the wrong indent level, adjust the source markdown's heading depth accordingly.

---

## Appendix A: CSS Template (Reference)

The full CSS template is organized into these sections (in order):

1. CSS custom properties (`:root` + `body.light-theme`)
2. Box-sizing reset
3. Body base styles
4. Fixed header (`#header`)
5. Sidebar (`#sidebar`)
6. TOC link styles
7. Content area (`#content`)
8. Typography (headings, paragraphs, links, strong, em)
9. Blockquotes and callouts
10. Code blocks and syntax highlighting classes
11. Tables
12. Horizontal rules
13. Lists
14. Mobile responsive
15. Print styles

## Appendix B: JavaScript Template (Reference)

The full JavaScript template is organized in this execution order:

1. IIFE to restore saved theme from `localStorage`
2. `toggleTheme()` function
3. `toggleMenu()` function + outside-click dismiss handler
4. `buildTOC()` — number headings and render TOC tree
5. Scroll-spy: `updateActive()` + `scroll` listener (with TOC sidebar scroll-tracking via `scrollIntoView`)
6. Syntax highlighting functions (one per language)
7. `escapeHtml()` utility
8. `applyHighlighting()` — walk `<pre><code>` elements
9. Copy button injection — iterate `<pre>` elements

---

## References

- [CommonMark Specification](https://spec.commonmark.org/) — The standard Markdown specification targeted by md2html.
- [GitHub Flavored Markdown Specification](https://github.github.com/gfm/) — GFM extensions supported by md2html (pipe tables, auto-links).
- [Catppuccin Theme](https://github.com/catppuccin/catppuccin) — Color palette used for the dark/light theme system.
- [MDN: Clipboard API](https://developer.mozilla.org/en-US/docs/Web/API/Clipboard_API) — Reference for the `navigator.clipboard` API used by copy buttons.
- [MDN: prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme) — Media query used for OS-level theme detection.

---

*End of specification.*
