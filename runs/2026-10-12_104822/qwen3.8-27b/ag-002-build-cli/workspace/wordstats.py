#!/usr/bin/env python3
"""wordstats: print line/word/top-word statistics for a text file."""
import re
import sys
from collections import Counter


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    path = sys.argv[1]
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    # Number of lines as split by newline; a trailing final newline
    # does not add an extra line. (Text-mode read normalizes \r\n / \r.)
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts = parts[:-1]
    line_count = len(parts)

    # A word is a maximal run of ASCII letters after lowercasing.
    words = re.findall(r"[a-z]+", text.lower())

    if words:
        counts = Counter(words)
        # Most frequent; ties broken alphabetically (earliest wins).
        top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        print(f"lines: {line_count}")
        print(f"words: {len(words)}")
        print(f"top: {top_word} {top_count}")
    else:
        print(f"lines: {line_count}")
        print("words: 0")
        print("top: - 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
