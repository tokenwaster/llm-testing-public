#!/usr/bin/env python3
"""Command-line tool that prints line count, total word count, and the top word.

Usage: python wordstats.py <path-to-text-file>
"""

import re
import sys


def count_lines(text):
    """Count lines as split by newline; a trailing final newline does not
    add an extra line."""
    if text == "":
        return 0
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    return len(parts)


def extract_words(text):
    """A word is a maximal run of ASCII letters (a-z) after lowercasing
    the whole text. Digits, punctuation and underscores separate words."""
    lowered = text.lower()
    return re.findall(r"[a-z]+", lowered)


def top_word(word_counts):
    """Return (word, count) for the most frequent word; ties broken
    alphabetically (earliest wins)."""
    if not word_counts:
        return "-", 0
    # Sort by count descending, then word ascending.
    best = min(word_counts.items(), key=lambda item: (-item[1], item[0]))
    return best[0], best[1]


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2

    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as exc:
        print("error: cannot read {}: {}".format(path, exc), file=sys.stderr)
        return 1

    lines = count_lines(text)
    words = extract_words(text)

    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1

    top, top_count = top_word(counts)

    print("lines: {}".format(lines))
    print("words: {}".format(len(words)))
    print("top: {} {}".format(top, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
