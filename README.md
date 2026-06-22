# md2html

Markdown to self-contained HTML converter.

The generated HTML is a single file with no external dependencies. It includes a dark/light theme toggle, a sidebar table of contents with scroll-spy, syntax highlighting for 7 languages, section numbering, callout blocks (info/warning/danger), copy buttons on code blocks, and a responsive layout with a mobile hamburger menu. The document degrades gracefully when JavaScript is disabled.

## Main Project

- `spec.md` — Full specification (format, pipeline, features)
- `agent.md` — LLM agent conventions, rules, and edge cases

## Example Documents

Each example consists of a Markdown source file in `input/` and its generated HTML output in `output/`:

| Topic | Input | Output |
|-------|-------|--------|
| EDI and GS1 | `input/edi-gs1.md` | `output/edi-gs1.html` |
| YAML Tutorial | `input/yaml_tutorial.md` | `output/yaml_tutorial.html` |
| GTFS Schedule | `input/gtfs_schedule.md` | `output/gtfs_schedule.html` |
| GTFS Realtime | `input/gtfs_realtime.md` | `output/gtfs_realtime.html` |

## License

MIT. See [LICENSE](LICENSE).
