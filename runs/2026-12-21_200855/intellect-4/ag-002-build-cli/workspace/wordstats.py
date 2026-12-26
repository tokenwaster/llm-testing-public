#!/usr/bin/env python3
"""wordstats.py - report line count, word count and top word of a text file."""

import re
import sys


def count_lines(text):
    """Number of lines as split by newline; a trailing final newline adds no extra line."""
    if not text:
        return 0
    n = text.count("\n")
    if not text.endswith("\n"):
        n += 1
    return n


def extract_words(text):
    """Maximal runs of ASCII letters a-z after lowercasing the whole text."""
    lowered = text.lower()
    return re.findall(r"[a-z]+", lowered)


def top_word(words):
    if not words:
        return "- 0"
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    best = None
    best_count = 0
    for w in sorted(counts):
        c = counts[w]
        if c > best_count:
            best_count = c
            best = w
    return "%s %d" % (best, best_count)


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2
    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
            text = fh.read()
    except OSError as exc:
        sys.stderr.write("cannot read %s: %s\n" % (path, exc))
        return 1

    lines = count_lines(text)
    words = extract_words(text)
    sys.stdout.write("lines: %d\n" % lines)
    sys.stdout.write("words: %d\n" % len(words))
    sys.stdout.write("top: %s\n" % top_word(words))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
