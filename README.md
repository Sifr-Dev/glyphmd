<div align="center">

<img src="assets/banner.svg" alt="glyphmd — Markdown to ANSI renderer" width="100%">

# glyphmd

```text
 ████ █     █   █ ████  █   █ █   █ ████
█     █     █   █ █   █ █   █ ██ ██ █   █
█  ██ █      ███  ████  █████ █ █ █ █   █
█   █ █       █   █     █   █ █   █ █   █
 ████ █████   █   █     █   █ █   █ ████
```

**Zero-dependency Markdown → ANSI terminal renderer for a documented CommonMark subset.**

<p>
  <img alt="Rust 2021" src="https://img.shields.io/badge/RUST-2021-dea584?style=for-the-badge&logo=rust&logoColor=white&labelColor=05070a">
  <img alt="Build: Cargo" src="https://img.shields.io/badge/BUILD-CARGO-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 25 passing" src="https://img.shields.io/badge/TESTS-25_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/glyphmd/actions/workflows/ci.yml/badge.svg">
</p>

</div>

Read Markdown in your terminal. glyphmd renders headings, lists, quotes, code
blocks and bold, italic, strikethrough and links as colored text. No
dependencies.

<p align="center"><a href="README.ar.md">العربية</a> · <strong>English</strong></p>

## Install

```sh
git clone https://github.com/Sifr-Dev/glyphmd.git
cd glyphmd
cargo build --release --locked
```

The binary is `./target/release/sifr-md`, and `cargo install --path .` puts it on
`PATH`. The crate and the command are both named `sifr-md`; the repository is
called glyphmd.

## Run it

Put this in `note.md`:

```markdown
# glyphmd

Some **bold**, *italic* and `code` here.

- first item
- second item

> quoted line
```

Render it with `./target/release/sifr-md note.md`. Colour is written as ANSI
escapes, so the copy below drops them with `sed` and keeps the text you see on
screen:

```console
$ ./target/release/sifr-md note.md | sed 's/\x1b\[[0-9;]*m//g'

# glyphmd
Some bold, italic and code here.
• first item
• second item
┃ quoted line
```

Headings come out bold in the accent colour, bullets and numbers get their own
colour, links are underlined with a dim URL, and everything else keeps its bytes.

```console
$ ./target/release/sifr-md --help
usage: sifr-md [file.md|-]

Render the documented Markdown subset as ANSI text. Reads stdin when no file is given.

$ ./target/release/sifr-md --version
sifr-md 0.1.0
```

## What it renders

| Markdown | Result |
|---|---|
| `#` to `####` headings, `---` | Styled headings and rules |
| `-` or `*` lists, `1.` lists | Bullet and numbered lists, no nesting |
| Fenced code | Printed as is, in the code colour |
| `>` quotes | Quote blocks |
| `**bold**` `*italic*` `` `code` `` `~~strike~~` | Styled text |
| `[text](url)` | Underlined text with a dim URL |
| `\` escapes | The next character is shown literally |

Multibyte UTF-8 characters stay whole. Invalid UTF-8 is replaced instead of
crashing. If the output pipe closes (`| head`), it exits quietly. Extra
arguments exit with code 2 and a usage message.

## Limits

- Not full CommonMark. No nested lists, tables, images, raw HTML, footnotes,
  setext headings, link references or autolinks.
- No syntax highlighting in code blocks.
- Paragraphs keep the source line breaks as spaces. No re-wrapping to the
  terminal width.
- Fixed colours for a dark terminal. No light mode and no `NO_COLOR` support.
- The whole input is read into memory before rendering.
- Inline emphasis is not CommonMark's delimiter algorithm: `**bold**` and
  `*italic*` match the first closing delimiter, so deeply nested emphasis can
  render differently from a spec-compliant renderer.

## What it does not do

- No `NO_COLOR` or `--plain` output, so there is no uncoloured mode yet.
- No width-aware reflow.
- No syntax highlighting for fenced code.
- No nested lists or nested quotes.
- No table rendering.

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
running 14 tests
test result: ok. 14 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 11 tests
test result: ok. 11 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

25 tests, 14 unit and 11 process-level, plus rustfmt, clippy and doc checks in
CI. The test record is in [docs/verification.md](docs/verification.md), and the
parser and renderer layout is in [docs/architecture.md](docs/architecture.md).

## License

MIT, see [LICENSE](LICENSE).

---

<p align="center">
  <img src="assets/negative-mark.svg" alt="Negative mark" width="40" height="40"><br>
  <a href="README.ar.md">العربية</a>
</p>
