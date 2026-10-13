#!/usr/bin/env python3
"""wordstats.py -- print basic statistics about a text file.

Usage: python wordstats.py <path-to-text-file>

Output (exactly three lines):
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>
"""

import re
import sys

WORD_RE = re.compile(r"[a-z]+")


def count_lines(text):
    """Number of lines in text.

    Lines are split by newline; a trailing final newline does not add an extra
    line.  The file is read with newline="" so no newline translation happens.
    """
    if not text:
        return 0
    lines = text.split("\n")
    # A trailing newline yields a final empty element which is not a real line.
    if lines and lines[-1] == "":
        lines.pop()
    return len(lines)


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 1

    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
            text = fh.read()
    except OSError as exc:
        print("error: cannot read %s: %s" % (path, exc), file=sys.stderr)
        return 1

    lowered = text.lower()
    words = WORD_RE.findall(lowered)

    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1

    if counts:
        # Most frequent first, ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    print("lines: %d" % count_lines(text))
    print("words: %d" % len(words))
    print("top: %s %d" % (top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
