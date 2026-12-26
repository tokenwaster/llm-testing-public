#!/usr/bin/env python3
"""wordstats.py - print line count, word count and most frequent word of a text file.

Usage: python wordstats.py <path-to-text-file>
"""
import re
import sys
from collections import Counter

WORD_RE = re.compile(r"[a-z]+")


def compute_stats(text):
    """Return (lines, words, top_word, top_count) for the given text."""
    # Lines: split by "\n"; a trailing final newline does not add an extra line.
    lines = text.count("\n")
    if text and not text.endswith("\n"):
        lines += 1

    # Words: maximal runs of ASCII letters after lowercasing the whole text.
    words = WORD_RE.findall(text.lower())
    if words:
        counts = Counter(words)
        # Highest count first; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        top_word, top_count = "-", 0

    return lines, len(words), top_word, top_count


def main(argv=None):
    argv = sys.argv if argv is None else argv
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2

    try:
        with open(argv[1], "rb") as f:
            data = f.read()
    except OSError as e:
        sys.stderr.write("wordstats: cannot read %s: %s\n" % (argv[1], e.strerror or e))
        return 1

    # Decode leniently so non-UTF-8 bytes never crash the tool; undecodable
    # bytes become U+FFFD, which is not a letter and so acts as a separator.
    text = data.decode("utf-8", errors="replace")

    lines, words, top_word, top_count = compute_stats(text)
    sys.stdout.write("lines: %d\nwords: %d\ntop: %s %d\n" % (lines, words, top_word, top_count))
    return 0


if __name__ == "__main__":
    sys.exit(main())
