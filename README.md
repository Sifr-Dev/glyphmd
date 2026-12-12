<div align="center">

<p align="center"><img src="assets/brand/product.svg" alt="glyphmd" width="64" height="64"></p>

# glyphmd

```text
 ████ █     █   █ ████  █   █ █   █ ████
█     █     █   █ █   █ █   █ ██ ██ █   █
█  ██ █      ███  ████  █████ █ █ █ █   █
█   █ █       █   █     █   █ █   █ █   █
 ████ █████   █   █     █   █ █   █ ████
```

**Zero-dependency Markdown to ANSI terminal renderer for a documented CommonMark subset.**

<p>
  <img alt="Rust 2021" src="https://img.shields.io/badge/RUST-2021-dea584?style=for-the-badge&logo=rust&logoColor=white&labelColor=05070a">
  <img alt="Build: Cargo" src="https://img.shields.io/badge/BUILD-CARGO-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 30 passing" src="https://img.shields.io/badge/TESTS-30_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/glyphmd/actions/workflows/ci.yml/badge.svg">
</p>

</div>

glyphmd reads Markdown and writes coloured text for a terminal. It covers a
small, documented subset of CommonMark with a parser that fits in one file. The
binary has no dependencies and no regex engine.

<p align="center"><a href="README.ar.md">العربية</a> · <strong>English</strong></p>

## Install

```sh
git clone https://github.com/Sifr-Dev/glyphmd.git
cd glyphmd
cargo build --release --locked
```

The binary is `./target/release/glyphmd`, and `cargo install --path .` puts it
on `PATH`. The crate and the command are both named `glyphmd`; the repository is
called glyphmd.

## Quick start

Render this README. `sed` removes the ANSI sequences so the text below is what
the terminal shows, and `head` keeps the excerpt short:

```console
$ ./target/release/glyphmd README.md | sed 's/\x1b\[[0-9;]*m//g' | head -n 10
<div align="center">
<p align="center"><img src="assets/brand/product.svg" alt="glyphmd" width="64" height="64"></p>

# glyphmd
 ████ █     █   █ ████  █   █ █   █ ████
█     █     █   █ █   █ █   █ ██ ██ █   █
█  ██ █      ███  ████  █████ █ █ █ █   █
█   █ █       █   █     █   █ █   █ █   █
 ████ █████   █   █     █   █ █   █ ████
Zero-dependency Markdown to ANSI terminal renderer for a documented CommonMark subset.
```

The first two lines are the HTML banner from the top of this file. glyphmd has
no HTML mode, so the tags are printed as text. The wordmark is a fenced block
and keeps its shape.

The repository's [`examples/note.md`](examples/note.md) shows the inline styles
and the block markers:

```markdown
# note

Some **bold**, *italic* and `code` here.

- first item
- second item

> quoted line
```

```console
$ ./target/release/glyphmd examples/note.md | sed 's/\x1b\[[0-9;]*m//g'

# note
Some bold, italic and code here.
• first item
• second item
┃ quoted line
```

Headings keep their `#` markers and pick up the accent colour, list markers are
accent coloured, quote lines get a dim bar, links are underlined with a dim
destination, and code text uses a light foreground on a dark surface. The exact
palette is in [docs/architecture.md](docs/architecture.md).

## What it renders

| Markdown | Output |
|---|---|
| `#` to `####` headings | Styled headings, markers kept |
| Paragraphs | One line, source lines joined with a space |
| `-` or `*` bullet lists | Bullet marker and item text, no nesting |
| `1.` ordered lists | Source number and item text, no nesting |
| Fenced code with three backticks | Lines kept verbatim, no highlighting |
| `>` quotes | Dim bar and italic text, no nested blocks |
| `---`, `***`, `___` rules | A dim 32-character rule |
| `**bold**`, `*italic*`, `` `code` ``, `~~strike~~` | Styled text |
| `[text](url)` | Underlined text with a dim destination |
| `\` escapes | The next character printed literally |

The full subset, including the rules for continuation lines and empty
delimiters, is in [docs/limits.md](docs/limits.md).

## What it does not do

- No HTML. Tags are copied as text, and entities such as `&amp;` are not
  decoded.
- No tables, images, footnotes, setext headings or indented code blocks. An
  image prints as `!`, its alt text and its source.
- No reference links, autolinks or link titles. A label is not inline parsed.
- No nested lists or quotes, and no task list checkboxes.
- No width awareness. Prose is not wrapped, code is not padded, and CJK or emoji
  width is not measured. Long lines and wide characters pass through as bytes.
- No colour control. ANSI is always written, including into a pipe or a file;
  `NO_COLOR`, `TERM` and the terminal size are ignored.
- No syntax highlighting and no line numbers.
- No streaming. The whole input is read into memory before rendering.
- No sanitisation. Escape and control bytes in the source reach the terminal.

## Terminal behaviour

| Situation | Result |
|---|---|
| Output piped or redirected | ANSI sequences are kept; the bytes match terminal output |
| Output closes early (`| head`) | Exit status 0, no error |
| Line longer than the window | Written whole; the terminal wraps it |
| CJK or emoji in the text | Passed through unchanged; nothing is aligned or padded |
| Invalid UTF-8 | Replaced with U+FFFD; rendering continues |
| Missing or unreadable file | Message on stderr, exit status 2 |
| More than one argument | Usage on stderr, exit status 2 |

There is no `--plain` flag and no uncoloured mode. Use
`sed 's/\x1b\[[0-9;]*m//g'` when plain text is needed.

## Testing

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
cargo test --locked --release --all-targets
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
```

```console
$ cargo test --locked --all-targets
running 17 tests
test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 13 tests
test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

30 tests, 17 unit and 13 process-level, plus rustfmt, clippy and doc checks in
CI. The test record is in [docs/verification.md](docs/verification.md).

Against the 652 examples in CommonMark 0.31.2, glyphmd reproduces the visible
text of 245. That comparison ignores style, block structure and line wrapping,
so it measures how much text survives, not conformance. The method, the section
table and the commands are in
[docs/verification.md](docs/verification.md).

The deep documents are also available in Arabic in [docs/ar/](docs/ar/).

<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="assets/brand/lockup-horizontal-light.svg"><img src="assets/brand/lockup-horizontal-dark.svg" alt="Sifr" width="240"></picture><br><sub><a href="https://sifr.is-a.dev/p/glyphmd/">glyphmd</a> · part of <a href="https://sifr.is-a.dev">Sifr</a> · <a href="assets/brand/README.md">Brand assets</a></sub></p>

## License

MIT, see [LICENSE](LICENSE). Copyright (c) 2026 Mohamed Salahy.
