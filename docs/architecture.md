# Architecture

One binary, one file, no dependencies. `src/main.rs` holds the ANSI palette, the
block parser, the inline scanner, the renderer, the CLI and the unit tests.

| Path | Responsibility |
|---|---|
| `src/main.rs` | ANSI constants, block parser, inline scanner, renderer, CLI, unit tests |
| `tests/cli.rs` | Process-level tests: stdin, files, `--help`, `--version`, bad arguments, broken pipe |
| `Cargo.toml` | Crate `sifr-md` 0.1.0, no dependencies |

Parsing produces a `Vec<Block>`: headings, rules, paragraphs, list items, code
fences and quotes. Rendering walks the blocks and writes once per line. There is
no abstract syntax tree for inline content; `inline` is a recursive scanner that
emits escape sequences directly, which keeps the code small but means the first
closing delimiter wins for emphasis.

## Input and output

The input is read whole, as bytes, and decoded lossily so a broken byte in a
document never stops the render. The output goes to any `Write`, which is how
the tests render into buffers and the CLI renders into stdout. A closed pipe is
detected and treated as a normal early exit; any other write error is reported
on stderr with exit code 2.

## Palette

Colours are fixed 256-colour codes for a dark terminal: accent `111` for
headings and list markers, `251` on `235` for inline and fenced code, `244` for
quote bars and the dim URL of a link, plus the standard bold, italic,
underline and strikethrough attributes. There is no theme detection and no
`NO_COLOR` handling yet.
