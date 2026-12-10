# Architecture

**English** | [العربية](ar/architecture.md)

glyphmd is one binary built from one source file. The crate has no dependencies,
no build script and no generated code.

| Path | Responsibility |
|---|---|
| `src/main.rs` | ANSI palette, block parser, inline scanner, renderer, CLI and unit tests |
| `tests/cli.rs` | Process-level tests: stdin, files, help, version, bad arguments, broken pipe, escapes and invalid UTF-8 |
| `scripts/commonmark-audit.py` | Development audit against the CommonMark example set; not part of the binary |
| `Cargo.toml` | Crate `glyphmd` 0.1.0, edition 2021, no dependencies |

## Pipeline

`main` reads the whole input as bytes, decodes it lossily and hands the text to
`parse_blocks`. The parser returns a `Vec<Block>`; `render` walks that vector
and writes one styled line per block. Inline content is not parsed into a tree.
Each block that carries text stores the source string, and `render` calls
`inline` on it at write time.

`read_input` reads a file with `fs::read` or stdin with `read_to_end`, then runs
`String::from_utf8`. Malformed bytes become U+FFFD instead of an error, so a
document with a few bad bytes still renders.

`parse_blocks` is a line-oriented state machine. It keeps an open paragraph
buffer, a list buffer, and a fence flag with the lines collected inside the
fence. A blank line closes the paragraph and the list. A heading, rule, quote,
list item or fence closes the open paragraph. A list closes when a non-indented
non-item line follows; an indented line continues the current item. The block
kinds are:

| Block | Payload |
|---|---|
| `Para` | One string, source lines joined with single spaces |
| `H` | Heading level 1 to 4 and the heading text |
| `CodeFence` | The fenced lines, verbatim |
| `List` | `ListItem::Bullet(depth, text)` or `ListItem::Ordered(depth, number, text)` |
| `Quote` | The text after `> ` on one source line |
| `Hr` | No payload |

All source lines are right-trimmed before block classification. Code fence
content is the exception: it is stored exactly as read, including trailing
spaces. Indentation is counted as bytes from the start of the line to the first
non-space character, and the renderer uses it to indent an item that started
with whitespace. Nested list markers are not parsed as new items; see
[limits.md](limits.md).

`inline` is a recursive byte-indexed scanner. At each position it checks, in
order, `**`, `*`, `` ` ``, `~~`, `[text](target)` and a backslash escape. An
emphasis or code delimiter is only consumed when a non-empty closer follows, so
input such as `**` or ```` `` ```` stays literal. Underscores are not
delimiters. Emphasis content is scanned recursively, link labels and code spans
are copied literally, and the first closing delimiter wins. That last rule is
the main difference from CommonMark's delimiter algorithm.

`render` takes `&mut impl Write`, which lets the unit tests write into a
`Vec<u8>` and the CLI write into a locked stdout. Paragraphs and list items call
`inline`; headings emit the literal `#` markers, list markers get their own
colour, quote lines get a dim bar, and fenced lines get the code colours.

## Input and output

The output goes to stdout with no terminal detection. Piped output carries the
same ANSI sequences as a terminal, and no code path checks `isatty`, `TERM`,
`NO_COLOR` or the window size. A closed pipe is recognised as
`ErrorKind::BrokenPipe` and ends the process quietly with status 0. Any other
write error is reported on stderr and exits 2.

The CLI accepts at most one argument. `-` means stdin, a bare filename is read,
no argument means stdin, and `--help`, `-h`, `--version` and `-V` are recognised
only as the sole argument. More than one argument, or any argument beginning
with `-` other than `-`, prints the usage line to stderr and exits 2. Input read
failures also exit 2.

## Palette

Colours are fixed 256-colour codes chosen for a dark terminal. There is no theme
detection and no colour switch.

| Element | Sequence |
|---|---|
| Headings 1 and 2 | accent `38;5;111`, bold |
| Headings 3 and 4 | bold |
| Paragraph text | reset only, no colour |
| Inline and fenced code | foreground `38;5;251`, background `48;5;235` |
| List markers | accent `38;5;111` |
| Quote bar | `38;5;244` |
| Rule | dim `2` |
| Link label | underline `4`; destination dim `2` |
| Strikethrough | `9` |

Every styled run ends with a reset (`ESC[0m`). Paragraph output ends with two
resets; that is harmless and keeps the writer simple.

## Tests

The unit tests live in `src/main.rs` and call the parser, scanner and renderer
directly. The integration tests in `tests/cli.rs` spawn
`CARGO_BIN_EXE_glyphmd` and assert on bytes, exit status and stderr. Test counts
and the current results are in [verification.md](verification.md).
