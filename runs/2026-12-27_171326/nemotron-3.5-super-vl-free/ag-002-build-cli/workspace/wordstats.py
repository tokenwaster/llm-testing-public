import sys
import re
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    # Lines: split by newline; trailing final newline does not add an extra line.
    if text == "":
        lines = 0
    else:
        # splitlines does not produce a trailing empty element for a final newline
        lines = len(text.splitlines())

    # Words: maximal runs of ASCII letters after lowercasing.
    lower = text.lower()
    words = re.findall(r"[a-z]+", lower)
    word_count = len(words)

    if words:
        counter = Counter(words)
        # Ties broken alphabetically (earliest wins): sort by (-count, word)
        top_word, top_count = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    else:
        top_word, top_count = "-", 0

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
