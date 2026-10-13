#!/usr/bin/env python3
import re
import sys
from collections import Counter


def main() -> None:
    path = sys.argv[1]
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    lines = len(text.splitlines())
    words = re.findall(r"[a-z]+", text.lower())
    total = len(words)

    if total == 0:
        top_word, top_count = "-", 0
    else:
        counts = Counter(words)
        # Highest count first; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0]))

    print(f"lines: {lines}")
    print(f"words: {total}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
