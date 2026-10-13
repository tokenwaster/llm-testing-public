#!/usr/bin/env python3
"""wordstats.py -- report basic statistics about the words in a text file.

Usage:
    python wordstats.py <path-to-text-file>

Prints exactly three lines to stdout:

    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

Definitions used:
  * A word is a maximal run of ASCII letters (a-z) after lowercasing the
    whole text.  Digits, punctuation, underscores and any other character
    separate words.
  * Lines are the newline-separated pieces of the file; a trailing final
    newline does not add an extra (empty) line.
  * "top" is the most frequent word; ties are broken alphabetically.
    If the file contains no words at all, "top: - 0" is printed.
"""

import re
import sys

_WORD_RE = re.compile(r"[a-z]+")


def read_text(path):
    """Read the file and return its contents as (unicode) text."""
    with open(path, "rb") as handle:
        data = handle.read()
    # Try the usual encodings; fall back to a lossless single-byte decode so
    # that we never crash on arbitrary input.  Non-ASCII characters only ever
    # act as word separators, so the choice does not affect the statistics.
    for encoding in ("utf-8", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def count_lines(text):
    """Number of lines, splitting on '\\n'.

    A trailing final newline does not add an extra line, and a completely
    empty file has no lines.
    """
    if text == "":
        return 0
    lines = text.count("\n")
    if not text.endswith("\n"):
        lines += 1
    return lines


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2

    path = argv[1]
    try:
        text = read_text(path)
    except OSError as exc:
        sys.stderr.write("wordstats: cannot read %s: %s\n" % (path, exc))
        return 1

    words = _WORD_RE.findall(text.lower())

    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1

    if counts:
        # Most frequent word; ties broken alphabetically (earliest wins).
        top_word = min(counts, key=lambda w: (-counts[w], w))
        top_count = counts[top_word]
    else:
        top_word, top_count = "-", 0

    print("lines: %d" % count_lines(text))
    print("words: %d" % len(words))
    print("top: %s %d" % (top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
