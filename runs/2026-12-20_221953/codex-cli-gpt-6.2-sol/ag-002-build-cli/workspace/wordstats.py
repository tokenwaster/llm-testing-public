import argparse
import re
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Count lines and words in a text file.")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()

    with args.path.open(encoding="utf-8", newline="\n") as file:
        text = file.read()

    line_count = text.count("\n") + bool(text and not text.endswith("\n"))
    counts = Counter(re.findall(r"[a-z]+", text.lower()))
    top_word = min(counts, key=lambda word: (-counts[word], word), default="-")

    print(f"lines: {line_count}")
    print(f"words: {counts.total()}")
    print(f"top: {top_word} {counts[top_word]}")


if __name__ == "__main__":
    main()
