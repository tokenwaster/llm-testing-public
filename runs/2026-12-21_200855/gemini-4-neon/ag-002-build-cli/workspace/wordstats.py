#!/usr/bin/env python3
"""Command-line tool to compute basic line and word statistics for a text file."""

from collections import Counter
import re
import sys

WORD_RE = re.compile(r"[a-z]+")


def analyze_file(path: str) -> tuple[int, int, str, int]:
    line_count = 0
    word_count = 0
    counts: Counter[str] = Counter()

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line_count += 1
            words = WORD_RE.findall(line.lower())
            word_count += len(words)
            counts.update(words)

    if counts:
        top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0]))
    else:
        top_word, top_count = "-", 0

    return line_count, word_count, top_word, top_count


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"Usage: python {argv[0]} <path-to-text-file>", file=sys.stderr)
        return 1

    path = argv[1]
    line_count, word_count, top_word, top_count = analyze_file(path)

    print(f"lines: {line_count}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
