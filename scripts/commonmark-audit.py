#!/usr/bin/env python3
"""Compare glyphmd's visible text with the CommonMark 0.31.2 example set.

Usage: commonmark-audit.py <sifr-md binary> <spec.json> [--verbose]

This is development tooling, not part of the binary. It uses only the Python
standard library. Download the example set with:

    curl -fsSL -o spec-0.31.2.json https://spec.commonmark.org/0.31.2/spec.json

For every example the renderer output is stripped of ANSI escapes and of the
block markers glyphmd adds: heading hashes, list bullets, quote bars and rule
lines. Ordered-list numbers are removed only on list lines. The expected HTML
is reduced to its visible text, with a block boundary as a space, no space at an
inline boundary, and a link destination appended after its label because
glyphmd prints the destination. Whitespace is collapsed on both sides and the
strings are compared.

The comparison ignores style, block structure and line wrapping. It shows how
much of the expected text survives the renderer. It is not a conformance test
and it does not inspect the generated ANSI attributes.
"""
import json
import re
import subprocess
import sys
from html.parser import HTMLParser

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
HEADING = re.compile(r"^#{1,4} ")
LIST = re.compile(r"^ *\x1b\[38;5;111m•\x1b\[0m ")
ORDERED_LINE = re.compile(r"^ *\x1b\[38;5;111m\d+\.\x1b\[0m ")
QUOTE = re.compile(r"^\x1b\[38;5;244m┃ ")
CODE = re.compile(r"^\x1b\[38;5;251m\x1b\[48;5;235m")
RULE = re.compile(r"^\x1b\[2m─+\x1b\[0m$")

BLOCK = {
    "address", "article", "aside", "blockquote", "details", "dialog", "dd",
    "div", "dl", "dt", "fieldset", "figcaption", "figure", "footer", "form",
    "h1", "h2", "h3", "h4", "h5", "h6", "header", "hgroup", "hr", "li",
    "main", "nav", "ol", "p", "pre", "section", "table", "ul",
}


class VisibleText(HTMLParser):
    """Reduce the expected HTML to the characters a reader would see."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in BLOCK or tag == "br":
            self.parts.append(" ")
        if tag == "a":
            self.links.append(attrs.get("href") or "")
        elif tag == "img":
            self.parts.append(" " + (attrs.get("alt") or "") + " ")

    def handle_endtag(self, tag):
        if tag == "a" and self.links:
            self.parts.append(" " + self.links.pop() + " ")
        if tag in BLOCK:
            self.parts.append(" ")

    def handle_data(self, data):
        self.parts.append(data)

    def text(self):
        return " ".join("".join(self.parts).split())


def expected_text(html):
    parser = VisibleText()
    parser.feed(html)
    parser.close()
    return parser.text()


def actual_text(output):
    lines = []
    for raw in output.split("\n"):
        if RULE.match(raw):
            continue
        if CODE.match(raw):
            lines.append(ANSI.sub("", CODE.sub("", raw)))
        elif QUOTE.match(raw):
            lines.append(ANSI.sub("", QUOTE.sub("", raw)))
        elif LIST.match(raw):
            lines.append(ANSI.sub("", LIST.sub("", raw)))
        elif ORDERED_LINE.match(raw):
            lines.append(ANSI.sub("", ORDERED_LINE.sub("", raw)))
        else:
            lines.append(HEADING.sub("", ANSI.sub("", raw)))
    return " ".join(" ".join(lines).split())


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    binary, spec_path = argv[1], argv[2]
    verbose = "--verbose" in argv[3:]
    with open(spec_path, encoding="utf-8") as handle:
        examples = json.load(handle)

    sections = {}
    matches = 0
    failures = []
    for example in examples:
        process = subprocess.run(
            [binary, "-"],
            input=example["markdown"].encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        actual = actual_text(process.stdout.decode("utf-8", "replace"))
        expected = expected_text(example["html"])
        ok = process.returncode == 0 and actual == expected
        stats = sections.setdefault(example["section"], [0, 0])
        stats[0] += 1
        if ok:
            matches += 1
            stats[1] += 1
        else:
            failures.append((example, actual, expected))

    total = len(examples)
    print(f"compared: {total}")
    print(f"visible-text match: {matches}")
    print(f"diverged: {total - matches}")
    print()
    print("section,total,match")
    for name in sorted(sections):
        section_total, section_match = sections[name]
        print(f"{name},{section_total},{section_match}")

    if verbose:
        print()
        for example, actual, expected in failures:
            print(f"example {example['example']} [{example['section']}]")
            print(f"  markdown: {example['markdown']!r}")
            print(f"  expected: {expected!r}")
            print(f"  actual:   {actual!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
