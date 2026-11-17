# Limits

**English** | [العربية](ar/limits.md)

glyphmd renders a fixed subset of Markdown. The subset is small on purpose: the
parser and renderer fit in one source file and the output is predictable. This
page is the full statement of what the subset contains, what it leaves out, and
how the renderer behaves at the terminal boundary.

## Supported syntax

Block constructs are recognised from the start of a line after leading
whitespace is removed, except for fenced code, which must begin at column 0.
Inline constructs are recognised inside paragraph, heading, list item and quote
text.

| Construct | Input | Output |
|---|---|---|
| Heading 1 to 4 | `# `, `## `, `### `, `#### ` then text | A line with the same `#` markers, accent colour on levels 1 and 2 and bold on all four |
| Paragraph | Consecutive non-blank lines | One line, source lines joined with a single space |
| Bullet list | `- ` or `* ` at the start of a line | `•` in the accent colour, item text with inline styles |
| Ordered list | Digits, `.` and non-empty text | The source number and a dot in the accent colour, item text with inline styles |
| List continuation | A following line indented with a space or tab | Appended to the previous item with a space |
| Fenced code | A line at column 0 that starts with three backticks | Every line up to the next line that starts with three backticks, on the code background, verbatim; the rest of the opening line is ignored |
| Block quote | `> ` then text | A dim bar, the text in italic, one output line per source line |
| Thematic break | `---`, `***` or `___` alone on a line | A 32-character dim rule |
| Bold | `**text**` | Bold text |
| Italic | `*text*` | Italic text |
| Strikethrough | `~~text~~` | Struck text (a GitHub extension, not CommonMark) |
| Code span | `` `text` `` | Text on the code foreground and background |
| Link | `[label](target)` | Underlined label, dim target after a space |
| Escape | `\` followed by any character | That character, literally |

An empty delimiter pair such as `**` or ```` `` ```` is not a style. It is
copied literally. The first non-empty closing delimiter wins, so nesting is
shallow and ambiguous emphasis can differ from CommonMark.

## Not supported

- Full CommonMark. glyphmd is a subset renderer and does not claim conformance.
- Nested lists and nested quotes. An indented list marker is continuation text
  for the item above it, and quote content is scanned for inline styles only.
- A quote marker without a space (`>` or `>text`) is paragraph text.
- Setext headings, indented code blocks, tables, footnotes and task list
  checkboxes.
- Link reference definitions, reference links, autolinks, link titles and empty
  destinations with angle brackets. A title is printed as part of the
  destination.
- Inline parsing inside link labels. `[**bold**](target)` prints the asterisks.
- Images. `![alt](source)` prints `!`, the alt text as an underlined label and
  the source as a dim destination.
- Multi-backtick code spans. Only a single pair of backticks is recognised.
- Tilde fences. Only backticks start a fence. Every line that begins with three
  backticks toggles the block, so extra backticks on the opening fence are
  ignored and the first later line that begins with three backticks closes it.
- Underscore emphasis. `_italic_` and `__bold__` stay literal.
- Entities. `&amp;` is printed as `&amp;`, not as `&`.
- HTML. Tags are copied as text, both block level and inline.
- Hard line breaks. Two trailing spaces or a trailing backslash do not break a
  paragraph; source lines are joined with a space.
- Syntax highlighting, line numbers and fence info strings.
- Smart punctuation, typographic quotes and footnotes.

## Terminal behaviour

None of the rendering code inspects the terminal. There is no `isatty` call, no
window-size query, no `COLUMNS` lookup, no `TERM` lookup and no `NO_COLOR`
handling. The consequences are deliberate and part of the contract:

| Situation | Behaviour |
|---|---|
| stdout is a pipe or a file | ANSI escapes are still written. Strip them with `sed 's/\x1b\[[0-9;]*m//g'` when plain text is needed; no width is detected |
| `NO_COLOR` is set | Ignored. There is no uncoloured mode and no `--plain` flag |
| A line is longer than the terminal | It is written as one line. The terminal wraps it; glyphmd does not |
| Text contains CJK or emoji | The bytes pass through unchanged. No width table is used, so nothing is padded or column-aligned |
| Output is cut off with `head` | The closed pipe ends the process with status 0 and no error |
| Input uses CRLF | The carriage return is removed by line splitting; the text renders normally |
| Input contains invalid UTF-8 | Malformed bytes become U+FFFD and rendering continues |
| Input contains escape or control bytes | They pass through unchanged. Treat untrusted Markdown as terminal input, not as safe text |
| The file is missing or unreadable | A message on stderr and exit status 2 |

The whole input is taken into memory before parsing and the whole block list is
held before rendering. Memory use is proportional to the document size. There is
no streaming mode and no line-length limit.

## Why the width is not measured

The renderer never needs a width. It does not wrap prose, pad code, align table
columns or centre headings. Every output line is assembled from the source text,
a fixed marker and escape sequences. Measuring the terminal would add
platform-specific code and would not change any output byte, so the binary stays
independent of the terminal it writes to.

This also means CJK and emoji are unchanged as characters and neutral as layout:
the terminal decides how wide they are, and glyphmd has no column to keep
aligned. A caller that needs a fixed-width layout should wrap or pad the output
after rendering.
