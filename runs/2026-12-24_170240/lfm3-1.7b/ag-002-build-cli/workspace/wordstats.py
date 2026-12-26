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

    # Number of lines (split by newline; trailing final newline does not add an extra line)
    line_count = len(content.splitlines())

    # Lowercase the whole text and extract maximal runs of ASCII letters
    lower_text = content.lower()
    words = re.findall(r'[a-z]+', lower_text)

    total_words = len(words)

    if total_words == 0:
        top_word = '-'
        top_count = 0
    else:
        freq = Counter(words)
        max_count = max(freq.values())
        # Ties broken alphabetically (earliest wins)
        top_candidates = [word for word, cnt in freq.items() if cnt == max_count]
        top_word = sorted(top_candidates)[0]
        top_count = max_count

    print(f"lines: {line_count}")
    print(f"words: {total_words}")
    print(f"top: {top_word} {top_count}")

if __name__ == "__main__":
    main()
