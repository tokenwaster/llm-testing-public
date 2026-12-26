#!/usr/bin/env python3
"""Print line, word, and most-frequent-word statistics for a text file."""

import re
import sys
from collections import Counter


def count_lines(text: str) -> int:
    """Count '\n'-separated lines, ignoring one trailing final newline."""
    lines = text.split("\n")
    # An empty file (or a file ending in a newline) has one final empty
    # split element that does not represent an additional line.
    if lines[-1] == "":
        lines.pop()
    return len(lines)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(
            "usage: python wordstats.py <path-to-text-file>",
            file=sys.stderr,
        )
        return 2

    try:
        # newline="" keeps the original line separators so that only "\n"
        # affects the line count (a bare "\r" is just a word separator).
        with open(argv[1], "r", encoding="utf-8", errors="replace", newline="") as file:
            text = file.read()
    except OSError as exc:
        print(f"wordstats: {exc}", file=sys.stderr)
        return 1

    counts = Counter(re.findall(r"[a-z]+", text.lower()))
    total_words = sum(counts.values())
    top_word, top_count = min(
        counts.items(),
        key=lambda item: (-item[1], item[0]),
        default=("-", 0),
    )

    print(f"lines: {count_lines(text)}")
    print(f"words: {total_words}")
    print(f"top: {top_word} {top_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
