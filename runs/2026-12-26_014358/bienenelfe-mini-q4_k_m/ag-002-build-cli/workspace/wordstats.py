import sys
import re
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>",
              file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    lines = len(text.splitlines())
    words = re.findall(r'[a-z]+', text.lower())
    total = len(words)

    print(f"lines: {lines}")
    print(f"words: {total}")

    if total:
        freq = Counter(words)
        max_count = max(freq.values())
        candidates = [w for w, c in freq.items() if c == max_count]
        top_word = min(candidates)  # alphabetically first among ties
        print(f"top: {top_word} {max_count}")
    else:
        print("top: - 0")


if __name__ == "__main__":
    main()
