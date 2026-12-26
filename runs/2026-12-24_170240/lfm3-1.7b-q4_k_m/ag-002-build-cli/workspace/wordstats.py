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

    lines = len(text.splitlines())
    lower_text = text.lower()
    words = re.findall(r'[a-z]+', lower_text)
    total_words = len(words)

    if total_words == 0:
        top_line = "top: - 0"
    else:
        counter = Counter(words)
        max_count = max(counter.values())
        candidates = [word for word, cnt in counter.items() if cnt == max_count]
        best_word = sorted(candidates)[0]  # alphabetical earliest wins
        top_line = f"top: {best_word} {max_count}"

    print(f"lines: {lines}")
    print(f"words: {total_words}")
    print(top_line)

if __name__ == "__main__":
    main()
