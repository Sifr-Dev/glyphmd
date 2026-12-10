# Verification

**English** | [العربية](ar/verification.md)

## Gates

CI runs these commands on every push to `main` and on every pull request. All
five pass locally on the release commit.

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
cargo test --locked --release --all-targets
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
```

## Tests

30 tests: 17 unit tests in `src/main.rs` and 13 process-level tests in
`tests/cli.rs`.

```console
$ cargo test --locked --all-targets
running 17 tests
test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 13 tests
test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

The release profile run repeats the same 30 tests with the same result.

The unit tests cover block parsing (headings and rules, verbatim fences, ordered
and bullet list collection, paragraph soft wrapping, heading and paragraph
order), inline styling, links, escape handling with multibyte characters, and
two robustness properties:

- `multibyte_utf8_survives_inline` and `invalid_utf8_is_lossily_replaced` check
  that UTF-8 is never split mid-character and that invalid bytes are replaced
  rather than fatal.
- `inline_never_panics_on_arbitrary_char_boundaries` walks arbitrary char
  boundaries through the inline scanner.

The CLI tests spawn the built binary and cover `--help` and `--version`, invalid
arguments exiting 2 without output, `-` reading stdin, ordered list markers,
heading and paragraph order, a closed stdout exiting without a panic, escapes
across multibyte text, markdown syntax suppressed after an escape, invalid UTF-8
rendered lossily, and truncated multibyte sequences not panicking.

## Terminal checks

These were run against the release binary.

Output piped to another process keeps its ANSI sequences:

```console
$ printf '# h\n' | ./target/release/glyphmd - | sed -n l
\033[38;5;111m\033[1m$
# h\033[0m$
```

`NO_COLOR` changes nothing, because the variable is never read:

```console
$ printf '# h\n' | NO_COLOR=1 ./target/release/glyphmd - | sed -n l
\033[38;5;111m\033[1m$
# h\033[0m$
```

A 5000-character line comes out as one 5000-character line. No width is queried
and no wrapping is applied:

```console
$ python3 -c "print('a'*5000)" | ./target/release/glyphmd - | sed 's/\x1b\[[0-9;]*m//g' | awk '{print length($0)}'
5000
```

Wide characters pass through unchanged:

```console
$ printf '你好 🙂 صفر\n' | ./target/release/glyphmd - | sed 's/\x1b\[[0-9;]*m//g'
你好 🙂 صفر
```

A consumer that stops reading closes the pipe without an error:

```console
$ seq 100000 | ./target/release/glyphmd - | head -n 2 >/dev/null; echo "${PIPESTATUS[1]}"
0
```

A missing file is reported on stderr and exits 2:

```console
$ ./target/release/glyphmd /tmp/opencode/missing.md; echo "exit=$?"
glyphmd: cannot read /tmp/opencode/missing.md: No such file or directory (os error 2)
exit=2
```

## CommonMark example audit

The audit renders every example from CommonMark 0.31.2 and compares the visible
text. It is development tooling and uses only the Python standard library.

```sh
curl -fsSL -o /tmp/opencode/spec-0.31.2.json https://spec.commonmark.org/0.31.2/spec.json
python3 scripts/commonmark-audit.py ./target/release/glyphmd /tmp/opencode/spec-0.31.2.json
```

```console
compared: 652
visible-text match: 245
diverged: 407

section,total,match
ATX headings,18,9
Autolinks,19,8
Backslash escapes,13,4
Blank lines,1,1
Block quotes,25,10
Code spans,22,9
Emphasis and strong emphasis,132,61
Entity and numeric character references,17,6
Fenced code blocks,29,8
HTML blocks,44,0
Hard line breaks,15,13
Images,22,1
Indented code blocks,12,10
Inlines,1,1
Link reference definitions,27,6
Links,90,15
List items,48,26
Lists,26,7
Paragraphs,8,8
Precedence,1,1
Raw HTML,20,7
Setext headings,27,12
Soft line breaks,2,2
Tabs,11,6
Textual content,3,3
Thematic breaks,19,11
```

The comparison strips ANSI escapes and the block markers glyphmd adds (heading
hashes, bullets, ordered numbers, quote bars and rules). It reduces the expected
HTML to visible text, appends a link destination after its label because glyphmd
prints the destination, and collapses whitespace. Style, block structure and
line wrapping are ignored.

This is a text-survival measure, not a conformance test. An indented code block
whose words survive as paragraph text counts as a match, and a hard break counts
because the words are unchanged. The section table shows where the text survives,
not a support matrix.

The 407 divergences cluster around input features the subset does not implement.
Each row counts examples whose Markdown contains the feature, and how many of
those diverge. The groups overlap, so they do not add up to 407:

| Feature in the example | Examples | Diverged |
|---|---:|---:|
| HTML tags | 101 | 89 |
| Reference links | 91 | 79 |
| Underscore emphasis | 75 | 41 |
| Indented code | 70 | 32 |
| Multi-backtick code spans | 44 | 33 |
| Images | 26 | 25 |
| Entities | 20 | 15 |
| Autolinks | 18 | 15 |
| Indented nested list markers | 18 | 14 |
| Tilde fences | 9 | 8 |
| Tabs | 13 | 7 |

Concrete divergences:

| Example | Input | glyphmd |
|---|---|---|
| 121 | A double-backtick code span | The two backticks stay as text |
| 132 | A fence indented by two spaces | Not a fence; the backticks and text render as a paragraph |
| 148 | An HTML table | Tags copied literally |
| 80 | A setext heading | The `=========` underline is printed as text |
| 228 | `> # Foo` | The quote bar is added but the heading is not parsed inside the quote |
| 307 | A nested bullet list | `- bar` stays as item text |
| 351 | `a * foo bar*` | Rendered as emphasis, because the first non-empty `*` closes it |
| 482 | A link with a title | The title is printed as part of the destination |
| 572 | An image | Printed as `!`, the alt text and the destination |
| 594 | An autolink | The angle brackets are printed as text |
