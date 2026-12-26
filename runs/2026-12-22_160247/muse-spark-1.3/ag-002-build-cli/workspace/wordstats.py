#!/usr/bin/env python3
"""wordstats: print line/word/top-word stats for a text file."""
import re
import sys
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        sys.exit(1)
    path = sys.argv[1]
    with open(path, "r", encoding="utf-8", errors="strict") as f:
        text = f.read()

    # lines: number of lines split by newline;
    # a trailing final newline does not add an extra line.
    if text == "":
        n_lines = 0
    elif text.endswith("\n"):
        n_lines = text.count("\n")
    else:
        n_lines = text.count("\n") + 1

    words = re.findall(r"[a-z]+", text.lower())
    n_words = len(words)

    if n_words == 0:
        top_word = "-"
        top_count = 0
    else:
        counts = Counter(words)
        max_count = max(counts.values())
        top_word = min(w for w, c in counts.items() if c == max_count)
        top_count = max_count

    sys.stdout.write(f"lines: {n_lines}\nwords: {n_words}\ntop: {top_word} {top_count}\n")


if __name__ == "__main__":
    main()
