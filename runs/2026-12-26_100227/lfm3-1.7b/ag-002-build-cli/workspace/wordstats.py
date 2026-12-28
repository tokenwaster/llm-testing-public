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
            content = f.read()
    except FileNotFoundError:
        print(f"File not found: {path}")
        sys.exit(1)

    lines = len(content.splitlines())
    text_lower = content.lower()
    words = re.findall(r'[a-z]+', text_lower)
    total_word_count = len(words)

    if not words:
        top_line = "top: - 0"
    else:
        counts = Counter(words)
        max_count = max(counts.values())
        candidates = [word for word, cnt in counts.items() if cnt == max_count]
        top_word = min(candidates)  # alphabetical earliest wins
        top_line = f"top: {top_word} {max_count}"

    print(f"lines: {lines}")
    print(f"words: {total_word_count}")
    print(top_line)

if __name__ == "__main__":
    main()
