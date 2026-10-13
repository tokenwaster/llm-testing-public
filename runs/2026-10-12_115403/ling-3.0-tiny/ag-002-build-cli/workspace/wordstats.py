#!/usr/bin/env python3
import sys
import re
from collections import Counter

def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    lines = text.splitlines()
    num_lines = len(lines)

    # Lowercase the whole text
    text_lower = text.lower()

    # Words are maximal runs of ASCII letters (a-z) after lowercasing.
    # Digits, punctuation and underscores separate words.
    words = re.findall(r'[a-z]+', text_lower)

    num_words = len(words)

    if num_words == 0:
        print(f"lines: {num_lines}")
        print("words: 0")
        print("top: - 0")
    else:
        counter = Counter(words)
        # Sort by (-count, word) so that highest count comes first, ties broken alphabetically (earliest wins)
        sorted_words = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
        top_word, top_count = sorted_words[0]
        print(f"lines: {num_lines}")
        print(f"words: {num_words}")
        print(f"top: {top_word} {top_count}")

if __name__ == "__main__":
    main()