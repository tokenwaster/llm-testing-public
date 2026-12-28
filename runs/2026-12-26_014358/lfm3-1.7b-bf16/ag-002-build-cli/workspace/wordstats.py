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

    # Number of lines (split by newline; trailing final newline does not add an extra line)
    lines = text.splitlines()
    line_count = len(lines)

    # Lowercase the whole text and extract maximal runs of ASCII letters
    lower_text = text.lower()
    words = re.findall(r'[a-z]+', lower_text)
    word_count = len(words)

    if word_count == 0:
        top_line = "top: - 0"
    else:
        freq = Counter(words)
        max_count = max(freq.values())
        candidates = [word for word, cnt in freq.items() if cnt == max_count]
        top_word = min(candidates)  # alphabetical earliest wins
        top_line = f"top: {top_word} {max_count}"

    print(f"lines: {line_count}")
    print(f"words: {word_count}")
    print(top_line)

if __name__ == "__main__":
    main()
