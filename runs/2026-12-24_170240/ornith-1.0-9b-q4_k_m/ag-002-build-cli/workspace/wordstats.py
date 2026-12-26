#!/usr/bin/env python3
import sys
import re
from collections import Counter

def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], 'r') as f:
        text = f.read()

    # Count lines: split by newline; trailing newline doesn't add an extra line
    lines = len(text.split('\n'))
    if text.endswith('\n'):
        lines -= 1

    # Extract words: maximal runs of ASCII letters after lowercasing
    lower_text = text.lower()
    words = re.findall(r'[a-z]+', lower_text)

    # Count word frequencies
    if words:
        counter = Counter(words)
        # Most frequent word; ties broken alphabetically (earliest wins)
        most_common_word, most_common_count = sorted(
            counter.items(), key=lambda x: (-x[1], x[0])
        )[0]
    else:
        most_common_word = '-'
        most_common_count = 0

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {most_common_word} {most_common_count}")

if __name__ == '__main__':
    main()
