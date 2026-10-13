#!/usr/bin/env python3
"""wordstats.py - print basic statistics about a text file.

Usage: python wordstats.py <path-to-text-file>

Output (exactly three lines on stdout):
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

A word is a maximal run of ASCII letters (a-z) after lowercasing the whole
text. Digits, punctuation and underscores separate words. `lines` counts
lines as split by newline (a trailing final newline adds no extra line).
`top` reports the most frequent word; ties break alphabetically (earliest
wins). If the file has no words, `top: - 0` is printed.
"""

import re
import sys
from collections import Counter


def count_lines(text):
    """Number of lines when splitting on newline; a trailing final newline
    does not add an extra line."""
    line_list = text.split("\n")
    if line_list and line_list[-1] == "":
        line_list.pop()
    return len(line_list)


def find_words(text):
    """Maximal runs of ASCII letters a-z after lowercasing the whole text."""
    return re.findall(r"[a-z]+", text.lower())


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2

    path = argv[1]
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as exc:
        print("error: cannot read {}: {}".format(path, exc), file=sys.stderr)
        return 1

    text = raw.decode("utf-8", errors="replace")

    n_lines = count_lines(text)
    words = find_words(text)

    counts = Counter(words)
    if counts:
        # Highest count first; ties broken by earliest word alphabetically.
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    print("lines: {}".format(n_lines))
    print("words: {}".format(len(words)))
    print("top: {} {}".format(top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
