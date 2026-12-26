import sys
import re
from collections import Counter

def main():
    if len(sys.argv) < 2:
        return

    path = sys.argv[1]
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        return

    # Count lines: a trailing final newline does not add an extra line.
    # splitlines() handles this behavior correctly.
    lines = content.splitlines()
    line_count = len(lines)

    # Find words: maximal run of ASCII letters (a-z) after lowercasing.
    words = re.findall(r'[a-z]+', content.lower())
    word_count = len(words)

    if not words:
        top_word = "-"
        top_count = 0
    else:
        counts = Counter(words)
        # Sort by count descending, then by word ascending (alphabetical).
        sorted_items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
        top_word, top_count = sorted_items[0]

    print(f"lines: {line_count}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")

if __name__ == "__main__":
    main()
