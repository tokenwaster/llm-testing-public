#!/usr/bin/env python3
"""Command-line tool that reports basic word statistics for a text file.

Usage:
    python wordstats.py <path-to-text-file>

Output (exactly three lines on stdout):
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

Definitions:
    * A word is a maximal run of ASCII letters (a-z) after lowercasing the
      whole text. Digits, punctuation and underscores separate words.
    * lines is the number of lines in the file (as split by newline; a
      trailing final newline does not add an extra line).
    * top is the most frequent word and its count. Ties are broken
      alphabetically (earliest wins). If the file has no words,
      "top: - 0" is printed.
"""

import re
import sys
from collections import Counter


def count_lines(text: str) -> int:
    """Number of lines as split by newline; a trailing final newline does
    not add an extra line."""
    if text == "":
        return 0
    if text.endswith("\n"):
        return text.count("\n")
    return text.count("\n") + 1


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2

    path = argv[1]
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as exc:
        print(f"wordstats: error: {exc}", file=sys.stderr)
        return 1

    text = raw.decode("utf-8", errors="replace")

    # Lowercase the whole text first, then take maximal runs of ASCII letters.
    words = re.findall(r"[a-z]+", text.lower())

    counts = Counter(words)
    if counts:
        # Most frequent; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    print(f"lines: {count_lines(text)}")
    print(f"words: {len(words)}")
    print(f"top: {top_word} {top_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
