#!/usr/bin/env python3
"""wordstats.py - simple word statistics for a text file.

Usage: python wordstats.py <path-to-text-file>

Prints exactly three lines to stdout:
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

Definitions:
- A word is a maximal run of ASCII letters (a-z) after lowercasing the
  whole text. Digits, punctuation and underscores separate words.
- `lines` is the number of lines as split by newline; a trailing final
  newline does not add an extra line.
- `top` is the most frequent word; ties are broken alphabetically
  (earliest wins). If there are no words, prints `top: - 0`.
"""

import re
import sys
from collections import Counter

WORD_RE = re.compile(r"[a-z]+")


def read_text(path):
    """Read the file without newline translation (no \\r\\n -> \\n mapping)."""
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
        return fh.read()


def count_lines(text):
    """Number of lines as split by '\\n'; a trailing newline adds nothing."""
    if not text:
        return 0
    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()  # the empty piece after the final newline
    return len(lines)


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2

    path = argv[1]
    try:
        text = read_text(path)
    except OSError as exc:
        sys.stderr.write("wordstats: cannot read %r: %s\n" % (path, exc))
        return 1

    lowered = text.lower()
    words = WORD_RE.findall(lowered)

    lines = count_lines(text)
    word_count = len(words)

    if words:
        counts = Counter(words)
        # Most frequent first; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    sys.stdout.write("lines: %d\n" % lines)
    sys.stdout.write("words: %d\n" % word_count)
    sys.stdout.write("top: %s %d\n" % (top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
