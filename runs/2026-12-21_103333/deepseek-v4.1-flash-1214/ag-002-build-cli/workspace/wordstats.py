#!/usr/bin/env python3
"""wordstats.py - print line count, word count and most frequent word of a text file.

Usage: python wordstats.py <path-to-text-file>

Definitions:
  * A word is a maximal run of ASCII letters (a-z) after lowercasing the text.
    Digits, punctuation and underscores separate words.
  * lines is the number of lines as split by newline; a trailing final newline
    does not add an extra line.
  * top is the most frequent word and its count; ties broken alphabetically.
"""

import re
import sys
from collections import Counter

WORD_RE = re.compile(r"[a-z]+")


def read_text(path):
    with open(path, "rb") as fh:
        data = fh.read()
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def count_lines(text):
    if text == "":
        return 0
    parts = text.split("\n")
    # A trailing newline terminates the last line; it does not start a new one.
    if parts and parts[-1] == "":
        parts.pop()
    return len(parts)


def count_words(text):
    return WORD_RE.findall(text.lower())


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2

    path = argv[1]
    try:
        text = read_text(path)
    except OSError as exc:
        sys.stderr.write("error: cannot read %r: %s\n" % (path, exc))
        return 1

    lines = count_lines(text)
    words = count_words(text)
    total = len(words)

    if total == 0:
        top_word, top_count = "-", 0
    else:
        counts = Counter(words)
        # Highest count first, ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))

    out = "lines: %d\nwords: %d\ntop: %s %d\n" % (lines, total, top_word, top_count)
    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
