import sys
import re
from collections import Counter

def main():
    if len(sys.argv) < 2:
        return

    file_path = sys.argv[1]
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        return

    # Count lines
    # "lines is the number of lines in the file (as split by newline; a trailing
    # final newline does not add an extra line)."
    # splitlines() handles this correctly.
    lines_list = content.splitlines()
    num_lines = len(lines_list)

    # Find words
    # "A word is a maximal run of ASCII letters (a-z) after lowercasing the
    # whole text. Digits, punctuation and underscores separate words."
    words = re.findall(r'[a-z]+', content.lower())
    num_words = len(words)

    # Find most frequent word
    # "top is the most frequent word and its count. Ties are broken alphabetically
    # (earliest wins). If the file has no words, print top: - 0."
    if not words:
        top_word = "-"
        top_count = 0
    else:
        counts = Counter(words)
        # Sort by count descending, then word ascending
        # To find the best, we can sort all unique words
        unique_words = sorted(counts.keys())
        max_count = -1
        best_word = ""
        for word in unique_words:
            if counts[word] > max_count:
                max_count = counts[word]
                best_word = word
        top_word = best_word
        top_count = max_count

    print(f"lines: {num_lines}")
    print(f"words: {num_words}")
    print(f"top: {top_word} {top_count}")

if __name__ == "__main__":
    main()
