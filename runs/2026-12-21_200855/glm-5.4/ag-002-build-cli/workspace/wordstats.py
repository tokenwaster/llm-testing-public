#!/usr/bin/env python3
"""wordstats.py - print line count, word count, and top word of a text file.

Usage: python wordstats.py <path-to-text-file>
"""

import re
import sys
from collections import Counter

WORD_RE = re.compile(r"[a-z]+")


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        print("error: {}".format(e), file=sys.stderr)
        return 1

    # Number of lines: split on newline; a trailing final newline does not
    # add an extra (empty) line.
    line_parts = text.split("\n")
    if line_parts and line_parts[-1] == "":
        line_parts.pop()
    num_lines = len(line_parts)

    # Words: maximal runs of ASCII letters in the lowercased text.
    words = WORD_RE.findall(text.lower())
    counts = Counter(words)

    if counts:
        # Highest count wins; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    print("lines: {}".format(num_lines))
    print("words: {}".format(len(words)))
    print("top: {} {}".format(top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
