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
        print(f"File not found: {path}")
        sys.exit(1)

    # Lines count
    lines = len(text.splitlines())

    # Words extraction
    lowered = text.lower()
    words = re.findall(r'[a-z]+', lowered)
    word_count = len(words)

    if word_count == 0:
        top_word, top_cnt = '-', 0
    else:
        counter = Counter(words)
        # Sort by (-count, word) to break ties alphabetically
        top_item = min(counter.items(), key=lambda x: (-x[1], x[0]))
        top_word, top_cnt = top_item

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_cnt}")

if __name__ == "__main__":
    main()
