#!/usr/bin/env python3
"""Command-line tool to compute line and word statistics for a text file.

Usage: python wordstats.py <path-to-text-file>

Prints exactly three lines:
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>
"""

import re
import sys
from collections import Counter


def main(argv):
    if len(argv) != 2:
        print(f"Usage: {argv[0]} <path-to-text-file>", file=sys.stderr)
        return 1

    path = argv[1]
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    # Number of lines as split by newline; a trailing final newline
    # does not add an extra line.
    if text == "":
        num_lines = 0
    else:
        num_lines = text.count("\n")
        if not text.endswith("\n"):
            num_lines += 1

    # Words: maximal runs of ASCII letters after lowercasing.
    words = re.findall(r"[a-z]+", text.lower())
    total_words = len(words)

    if words:
        counts = Counter(words)
        # Most frequent; ties broken alphabetically (earliest wins).
        top_word = min(counts, key=lambda w: (-counts[w], w))
        top_count = counts[top_word]
    else:
        top_word = "-"
        top_count = 0

    print(f"lines: {num_lines}")
    print(f"words: {total_words}")
    print(f"top: {top_word} {top_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
