#!/usr/bin/env python3
"""Print line count, word count, and most frequent word for a text file."""

import re
import sys
from collections import Counter


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8", newline="") as f:
        text = f.read()

    if text == "":
        line_count = 0
    else:
        parts = text.split("\n")
        if parts[-1] == "":
            parts.pop()
        line_count = len(parts)

    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)
    if counts:
        top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0]))
    else:
        top_word, top_count = "-", 0

    print(f"lines: {line_count}")
    print(f"words: {len(words)}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
