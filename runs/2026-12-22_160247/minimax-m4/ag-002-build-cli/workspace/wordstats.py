#!/usr/bin/env python3
"""Print simple statistics about the words in a text file.

Usage:
    python wordstats.py <path-to-text-file>

Output (exactly three lines):
    lines: <number of lines>
    words: <total word count>
    top: <most frequent word> <count>
"""

import re
import sys

# Words are maximal runs of ASCII letters; everything else separates them.
WORD_RE = re.compile(r"[a-z]+")


def read_text(path):
    """Read a file and decode it as UTF-8, never failing on odd bytes."""
    with open(path, "rb") as handle:
        data = handle.read()
    return data.decode("utf-8", errors="replace")


def count_lines(text):
    """Number of lines when splitting on '\\n'; a final newline adds nothing."""
    if not text:
        return 0
    return text.count("\n") + (0 if text.endswith("\n") else 1)


def find_words(text):
    """Return every word: a maximal run of ASCII letters in the lowered text."""
    return WORD_RE.findall(text.lower())


def top_word(words):
    """Most frequent word; ties are broken alphabetically.

    Returns a (word, count) pair, or ("-", 0) when there are no words.
    """
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    if not counts:
        return "-", 0
    best = min(counts, key=lambda word: (-counts[word], word))
    return best, counts[best]


def _use_unix_newlines():
    """Emit '\\n' line endings even on platforms that default to '\\r\\n'."""
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is None:
        return
    try:
        reconfigure(newline="\n")
    except (ValueError, OSError, TypeError):
        pass


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: python wordstats.py <path-to-text-file>\n")
        return 2

    path = argv[1]
    try:
        text = read_text(path)
    except OSError as exc:
        sys.stderr.write("error: cannot read %s: %s\n" % (path, exc))
        return 1

    words = find_words(text)
    word, count = top_word(words)

    _use_unix_newlines()
    sys.stdout.write("lines: %d\n" % count_lines(text))
    sys.stdout.write("words: %d\n" % len(words))
    sys.stdout.write("top: %s %d\n" % (word, count))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
