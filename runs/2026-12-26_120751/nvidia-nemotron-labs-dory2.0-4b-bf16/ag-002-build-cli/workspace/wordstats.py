#!/usr/bin/env python3
import sys
import re
import os

def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]

    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    # Count lines: split by newline; trailing final newline does not add extra line.
    # Formula: count of '\n' plus one if there is content and it doesn't end with '\n'.
    if text == '':
        lines = 0
    else:
        lines = text.count('\n') + (1 if not text.endswith('\n') else 0)

    # Words: maximal runs of ASCII letters (a-z) after lowercasing.
    words = re.findall(r'[a-z]+', text.lower())

    # Total word count.
    word_count = len(words)

    # Most frequent word with tie-breaking (earliest alphabetically wins).
    if word_count == 0:
        top_word = '-'
        top_count = 0
    else:
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        # Sort by (-count, word) so that highest count comes first,
        # and alphabetically earliest wins ties.
        top_word, top_count = sorted(freq.items(), key=lambda x: (-x[1], x[0]))[0]

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")

if __name__ == '__main__':
    main()