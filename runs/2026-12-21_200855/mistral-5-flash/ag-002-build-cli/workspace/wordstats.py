#!/usr/bin/env python3
"""Print line, word, and most-frequent-word statistics for a text file."""

import re
import sys
from collections import Counter


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        return 2

    # newline="" preserves the file's contents so lines are split only on '\n'.
    with open(sys.argv[1], "r", encoding="utf-8", newline="") as file:
        text = file.read()

    split_lines = text.split("\n")
    if split_lines[-1] == "":
        # This removes the empty sentinel after a trailing newline (and also
        # correctly gives zero lines for an empty file).
        split_lines.pop()

    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)

    print(f"lines: {len(split_lines)}")
    print(f"words: {len(words)}")
    if counts:
        top_word = min(counts, key=lambda word: (-counts[word], word))
        print(f"top: {top_word} {counts[top_word]}")
    else:
        print("top: - 0")

    return 0


if __name__ == "__main__":
    sys.exit(main())
