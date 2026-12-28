#!/usr/bin/env python3
"""Command-line tool: print line count, word count, and top word."""

import sys
import re
from collections import Counter


def count_lines(text: str) -> int:
    """Number of lines split by newline; a trailing final newline does not
    add an extra line. Empty text has 0 lines."""
    if text == "":
        return 0
    return text.count("\n") + (0 if text.endswith("\n") else 1)


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    lines = count_lines(text)

    # Words: maximal runs of ASCII letters after lowercasing.
    lowered = text.lower()
    words = re.findall(r"[a-z]+", lowered)
    word_count = len(words)

    if words:
        counter = Counter(words)
        max_count = max(counter.values())
        # Tie-break alphabetically (earliest wins).
        top_word = min(w for w, c in counter.items() if c == max_count)
        top = f"{top_word} {max_count}"
    else:
        top = "- 0"

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top}")


if __name__ == "__main__":
    main()
