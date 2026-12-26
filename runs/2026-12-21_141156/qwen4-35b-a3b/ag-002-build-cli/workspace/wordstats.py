#!/usr/bin/env python3
"""Print line count, word count, and top word of a text file.

Usage: python wordstats.py <path-to-text-file>
"""
import re
import sys
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)

    # A trailing final newline does not add an extra line.
    if text.endswith("\n"):
        text_for_lines = text[:-1]
        line_count = len(text_for_lines.split("\n")) if text_for_lines else 0
    else:
        line_count = len(text.split("\n")) if text else 0

    words = re.findall(r"[a-z]+", text.lower())

    print(f"lines: {line_count}")
    print(f"words: {len(words)}")

    if words:
        counts = Counter(words)
        top_word = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        print(f"top: {top_word[0]} {top_word[1]}")
    else:
        print("top: - 0")


if __name__ == "__main__":
    main()
