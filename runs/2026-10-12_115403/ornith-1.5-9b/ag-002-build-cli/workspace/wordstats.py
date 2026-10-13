#!/usr/bin/env python3
"""Print basic word statistics for a text file.

Usage: python wordstats.py <path-to-text-file>

Prints exactly three lines:
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>
"""

import re
import sys
from collections import Counter


def count_lines(content):
    """Number of lines when splitting on newline; a trailing newline adds none."""
    if content == "":
        return 0
    parts = content.split("\n")
    if content.endswith("\n"):
        return len(parts) - 1
    return len(parts)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: python wordstats.py <path-to-text-file>\n")
        sys.exit(1)

    with open(sys.argv[1], "rb") as f:
        content = f.read().decode("latin-1")

    lines = count_lines(content)

    # A word is a maximal run of ASCII letters after lowercasing the whole text.
    words = re.findall(r"[a-z]+", content.lower())
    total_words = len(words)

    if not words:
        top_word, top_count = "-", 0
    else:
        counts = Counter(words)
        # Sort by count descending, then alphabetically ascending for ties.
        top_word, top_count = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]

    print(f"lines: {lines}")
    print(f"words: {total_words}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
