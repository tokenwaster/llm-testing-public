#!/usr/bin/env python3
import re
import sys
from collections import Counter


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    # Lines: split by newline; a trailing final newline does not add an extra line.
    if text == "":
        lines = 0
    else:
        lines = text.count("\n") + (0 if text.endswith("\n") else 1)

    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)

    if counts:
        # Most frequent; ties broken alphabetically (earliest wins).
        top_word, top_count = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    else:
        top_word, top_count = "-", 0

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
