#!/usr/bin/env python3
"""wordstats.py - print line count, word count and most frequent word of a text file.

Usage: python wordstats.py <path-to-text-file>

Output (exactly three lines on stdout):
    lines: <number of lines>
    words: <total word count>
    top: <word> <count>
"""

import re
import sys
from collections import Counter

WORD_RE = re.compile(r"[a-z]+")


def count_lines(text):
    """Number of lines, split by newline; a trailing final newline adds no line."""
    if not text:
        return 0
    parts = text.split("\n")
    if parts[-1] == "":
        parts.pop()
    return len(parts)


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 1

    path = argv[1]
    # newline="" disables newline translation so lines are split strictly on '\n'.
    with open(path, "r", encoding="utf-8", errors="replace",
              newline="") as f:
        text = f.read()

    words = WORD_RE.findall(text.lower())
    counts = Counter(words)

    if counts:
        # Most frequent; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    print("lines: %d" % count_lines(text))
    print("words: %d" % len(words))
    print("top: %s %d" % (top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
