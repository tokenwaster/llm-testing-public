#!/usr/bin/env python3
"""Count lines, words, and report the top word in a text file."""

import re
import sys


def count_lines(text):
    """Number of lines as split by newline; a trailing final newline does not add an extra line."""
    if text == "":
        return 0
    parts = text.split("\n")
    # A trailing newline produces a spurious empty final element.
    if text.endswith("\n"):
        parts = parts[:-1]
    return len(parts)


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2

    path = argv[1]
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()

    line_count = count_lines(text)

    # A word is a maximal run of ASCII letters after lowercasing the whole text.
    words = re.findall(r"[a-z]+", text.lower())
    word_count = len(words)

    if not words:
        top_line = "top: - 0"
    else:
        counts = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        # Most frequent; ties broken alphabetically (earliest wins).
        best_word = min(counts.keys(), key=lambda w: (-counts[w], w))
        top_line = "top: {} {}".format(best_word, counts[best_word])

    print("lines: {}".format(line_count))
    print("words: {}".format(word_count))
    print(top_line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
