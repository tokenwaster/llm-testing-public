#!/usr/bin/env python3
import sys
import re

def main():
    if len(sys.argv) < 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)
    path = sys.argv[1]
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    # count lines: split by newline, trailing final newline does not add extra line
    lines = len(text.splitlines())
    # extract words: maximal runs of ASCII letters after lowercasing
    lowered = text.lower()
    words = re.findall(r'[a-z]+', lowered)
    word_count = len(words)
    # determine top word
    if word_count == 0:
        top_word = '-'
        top_count = 0
    else:
        # count frequencies
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        # find max count, then alphabetically first among those
        max_count = max(freq.values())
        # collect candidates with max_count
        candidates = [w for w, c in freq.items() if c == max_count]
        # alphabetical order: smallest word wins
        candidates.sort()  # ascending alphabetical
        top_word = candidates[0]
        top_count = max_count
    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")

if __name__ == '__main__':
    main()