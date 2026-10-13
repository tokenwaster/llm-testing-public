import sys
import re
from collections import Counter

def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv[1]
    with open(filepath, 'r') as f:
        text = f.read()

    # Count lines: splitlines() handles trailing newline correctly
    lines = text.splitlines()
    num_lines = len(lines)

    # Lowercase and extract words (maximal runs of ASCII letters)
    lower_text = text.lower()
    words = re.findall(r'[a-z]+', lower_text)
    num_words = len(words)

    # Find top word
    if num_words == 0:
        top_word = "-"
        top_count = 0
    else:
        counts = Counter(words)
        # Sort by (-count, word) to get highest count first, then alphabetical
        top_word, top_count = min(counts.items(), key=lambda x: (-x[1], x[0]))

    print(f"lines: {num_lines}")
    print(f"words: {num_words}")
    print(f"top: {top_word} {top_count}")

if __name__ == "__main__":
    main()
