#!/usr/bin/env python3
"""wordstats.py - print line count, word count, and most frequent word.

Usage: python wordstats.py <path-to-text-file>
"""

import re
import sys
from collections import Counter


def main(argv):
    if len(argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2

    path = argv[1]
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    # Lines: split by newline; a trailing final newline does not add a line.
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    # Words: maximal runs of ASCII letters after lowercasing.
    words = re.findall(r"[a-z]+", text.lower())

    counts = Counter(words)
    if counts:
        # Most frequent; ties broken alphabetically (earliest wins).
        top_word = min(counts, key=lambda w: (-counts[w], w))
        top_count = counts[top_word]
    else:
        top_word, top_count = "-", 0

    print(f"lines: {len(lines)}")
    print(f"words: {len(words)}")
    print(f"top: {top_word} {top_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
