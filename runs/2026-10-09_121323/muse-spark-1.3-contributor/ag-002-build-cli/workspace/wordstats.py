#!/usr/bin/env python3
import sys
import re
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        sys.exit(1)
    path = sys.argv[1]
    with open(path, "r", encoding="utf-8", errors="ignore", newline="") as f:
        text = f.read()

    # lines: number of lines as split by newline; trailing final newline does not add extra line
    if text == "":
        n_lines = 0
    else:
        parts = text.split("\n")
        # Remove trailing empty element caused by final newline
        if text.endswith("\n"):
            parts = parts[:-1]
        n_lines = len(parts)

    # words: maximal runs of ASCII letters after lowercasing
    words = re.findall(r"[a-z]+", text.lower())
    n_words = len(words)

    if n_words == 0:
        top_word = "-"
        top_count = 0
    else:
        counts = Counter(words)
        max_count = max(counts.values())
        # ties broken alphabetically (earliest wins)
        candidates = [w for w, c in counts.items() if c == max_count]
        top_word = min(candidates)
        top_count = max_count

    sys.stdout.write(f"lines: {n_lines}\n")
    sys.stdout.write(f"words: {n_words}\n")
    sys.stdout.write(f"top: {top_word} {top_count}\n")


if __name__ == "__main__":
    main()
