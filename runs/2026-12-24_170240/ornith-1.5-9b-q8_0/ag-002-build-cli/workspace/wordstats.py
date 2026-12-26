#!/usr/bin/env python3
"""Print line count, total word count, and the most frequent word of a text file.

Usage:
    python wordstats.py <path-to-text-file>

Output (exactly three lines):
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

A "word" is a maximal run of ASCII letters (a-z) after lowercasing the whole
text. Digits, punctuation and underscores separate words. Lines are split by
newline; a trailing final newline does not add an extra line. Ties for the
most frequent word are broken alphabetically (earliest wins). If the file has
no words, "top" is reported as "- 0".
"""

import re
import sys
from collections import Counter


def count_lines(content: str) -> int:
    """Count lines split by newline; a trailing newline adds no extra line."""
    if content == "":
        return 0
    lines = content.count("\n")
    if not content.endswith("\n"):
        lines += 1
    return lines


def extract_words(content: str):
    """Return the list of words (maximal runs of ASCII letters)."""
    return re.findall(r"[a-z]+", content.lower())


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("Usage: python wordstats.py <path-to-text-file>\n")
        return 1

    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            content = handle.read()
    except OSError as exc:
        sys.stderr.write(f"Error reading {path!r}: {exc}\n")
        return 1

    words = extract_words(content)
    lines = count_lines(content)

    if words:
        counter = Counter(words)
        max_count = max(counter.values())
        top_word = min(word for word, count in counter.items() if count == max_count)
        top = f"{top_word} {max_count}"
    else:
        top = "- 0"

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {top}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
