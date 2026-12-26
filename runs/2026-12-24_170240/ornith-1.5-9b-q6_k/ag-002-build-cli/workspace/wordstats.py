#!/usr/bin/env python3
"""wordstats.py

Usage: python wordstats.py <path-to-text-file>

Prints three lines to stdout:
    lines: <number of lines in the file>
    words: <total word count>
    top: <word> <count>

A word is a maximal run of ASCII letters (a-z) after lowercasing the whole
text. Digits, punctuation and underscores separate words. Lines are counted by
splitting on newline, where a trailing final newline does not add an extra
line. The "top" word is the most frequent one; ties are broken alphabetically
(earliest wins). If the file has no words, "top: - 0" is printed.
"""
import re
import sys
from collections import Counter


def count_lines(content: str) -> int:
    """Number of lines: split by newline; a trailing newline adds no line."""
    if content == "":
        return 0
    parts = content.split("\n")
    if parts and parts[-1] == "":
        parts.pop()  # drop the empty segment produced by a trailing newline
    return len(parts)


def main() -> None:
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: python wordstats.py <path-to-text-file>\n")
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    lines = count_lines(content)

    # Lowercase first, then extract maximal runs of ASCII letters a-z.
    words = re.findall(r"[a-z]+", content.lower())
    word_count = len(words)

    if word_count == 0:
        top_word, top_count = "-", 0
    else:
        # Most frequent first; ties broken alphabetically (earliest wins).
        top_word, top_count = sorted(
            Counter(words).items(), key=lambda kv: (-kv[1], kv[0])
        )[0]

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
