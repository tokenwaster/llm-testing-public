import sys
import re


def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"File not found: {path}", file=sys.stderr)
        sys.exit(1)

    # Count lines: trailing final newline does not add an extra line
    if not content:
        lines = 0
    elif content.endswith("\n"):
        lines = len(content[:-1].split("\n"))
    else:
        lines = len(content.split("\n"))

    # Extract words: maximal runs of ASCII letters after lowercasing
    lower = content.lower()
    words = re.findall(r"[a-z]+", lower)
    word_count = len(words)

    # Find top word
    if word_count == 0:
        top_word = "-"
        top_count = 0
    else:
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        # Sort by count descending, then word ascending (alphabetical)
        sorted_words = sorted(freq.items(), key=lambda x: (-x[1], x[0]))
        top_word = sorted_words[0][0]
        top_count = sorted_words[0][1]

    print(f"lines: {lines}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()