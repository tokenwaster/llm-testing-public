#!/usr/bin/env python3
import sys
import re
from collections import Counter

def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>")
        sys.exit(1)

    path = sys.argv[1]
    try:
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: file '{path}' not found.")
        sys.exit(1)

    # Number of lines (split by newline; trailing final newline does not add an extra line)
    lines = len(text.splitlines())

    # Lowercase the whole text before extracting words
    lower_text = text.lower()

    # A word is a maximal run of ASCII letters a-z after lowercasing.
    words = re.findall(r'[a-z]+', lower_text)
    word_count = len(words)

    if word_count == 0:
        top_line = "top: - 0"
    else:
        counts = Counter(words)
        max_count = max(counts.values())
        # Ties broken alphabetically (earliest wins) -> pick min among those with max count
        candidates = [word for word, cnt in counts.items() if cnt == max_count]
        top_word = min(candidates)
        top_line = f"top: {top_word} {max_count}"

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(top_line)

if __name__ == "__main__":
    main()
