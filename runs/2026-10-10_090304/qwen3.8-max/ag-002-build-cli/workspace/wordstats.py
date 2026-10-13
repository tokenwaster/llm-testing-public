#!/usr/bin/env python3
"""wordstats.py -- report line count, word count and the most frequent word.

Usage:
    python wordstats.py <path-to-text-file>

Output (exactly three lines on stdout):
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

Definitions used here:
  * A *word* is a maximal run of ASCII letters (a-z) after the whole text has
    been lowercased.  Digits, punctuation, underscores and whitespace all act
    as separators.
  * ``lines`` is the number of lines in the file, split on "\\n".  A single
    trailing final newline does not add an extra (empty) line.
  * ``top`` is the most frequent word together with its count.  Ties are
    broken alphabetically (the earliest word wins).  When the file contains no
    words at all, ``top: - 0`` is printed.
"""

from __future__ import annotations

import re
import sys
from collections import Counter

# A word: maximal run of ASCII lowercase letters (text is lowercased first).
WORD_RE = re.compile(r"[a-z]+")

# Placeholder used when the file contains no words.
NO_WORD = "-"


def count_lines(text: str) -> int:
    """Return the number of '\\n'-separated lines in *text*.

    A trailing final newline does not create an extra empty line, and a
    completely empty text has zero lines.
    """
    if not text:
        return 0
    lines = text.split("\n")
    if lines and lines[-1] == "":
        # Text ended with a newline -> drop the phantom empty last line.
        lines.pop()
    return len(lines)


def find_words(text: str) -> list[str]:
    """Lowercase *text* and return every maximal run of ASCII letters."""
    return WORD_RE.findall(text.lower())


def top_word(words) -> tuple[str, int]:
    """Return ``(word, count)`` for the most frequent word.

    Ties are broken alphabetically.  An empty iterable yields ``('-', 0)``.
    """
    counts = Counter(words)
    if not counts:
        return NO_WORD, 0
    # Highest count first, then alphabetically earliest word.
    word = min(counts, key=lambda w: (-counts[w], w))
    return word, counts[word]


def read_text(path: str) -> str:
    """Read *path* as text, tolerating bytes that are not valid UTF-8."""
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
        return fh.read()


def compute_stats(text: str) -> tuple[int, int, str, int]:
    """Return ``(lines, words, top_word, top_count)`` for *text*."""
    words = find_words(text)
    top, top_count = top_word(words)
    return count_lines(text), len(words), top, top_count


def format_report(lines: int, words: int, top: str, top_count: int) -> str:
    """Build the exact three-line report."""
    return "lines: {}\nwords: {}\ntop: {} {}".format(lines, words, top, top_count)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write("usage: {} <path-to-text-file>\n".format(
            argv[0] if argv else "wordstats.py"))
        return 2

    path = argv[1]
    try:
        text = read_text(path)
    except OSError as exc:
        sys.stderr.write("error: cannot read {}: {}\n".format(path, exc.strerror or exc))
        return 1

    sys.stdout.write(format_report(*compute_stats(text)) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
