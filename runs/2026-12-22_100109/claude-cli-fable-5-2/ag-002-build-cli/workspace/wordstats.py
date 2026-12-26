#!/usr/bin/env python3
"""Print line count, word count and the most frequent word of a text file."""
import re
import sys
from collections import Counter


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2
    try:
        with open(argv[1], "rb") as f:
            data = f.read()
    except OSError as e:
        sys.stderr.write("error: %s\n" % e)
        return 1

    text = data.decode("utf-8", errors="replace")

    lines = text.count("\n")
    if text and not text.endswith("\n"):
        lines += 1

    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)

    if counts:
        word, count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        word, count = "-", 0

    sys.stdout.write("lines: %d\nwords: %d\ntop: %s %d\n" % (lines, len(words), word, count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
