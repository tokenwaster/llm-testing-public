#!/usr/bin/env python3
"""Report line, word, and most-frequent-word statistics for a text file."""

from collections import Counter
import re
import sys


def word_stats(text: str) -> tuple[int, int, str, int]:
    """Return the line count, word count, top word, and top word's count."""
    if not text:
        line_count = 0
    else:
        line_count = text.count("\n") + (0 if text.endswith("\n") else 1)

    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)

    if counts:
        top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0]))
    else:
        top_word, top_count = "-", 0

    return line_count, len(words), top_word, top_count


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        raise SystemExit(2)

    with open(sys.argv[1], "r", encoding="utf-8") as file:
        text = file.read()

    line_count, word_count, top_word, top_count = word_stats(text)
    print(f"lines: {line_count}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
