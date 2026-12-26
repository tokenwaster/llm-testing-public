import argparse
from collections import Counter
import re


def main():
    parser = argparse.ArgumentParser(description="Count lines and ASCII words in a text file.")
    parser.add_argument("path", help="path to the text file")
    args = parser.parse_args()

    with open(args.path, encoding="utf-8", newline="") as file:
        text = file.read()

    lines = text.count("\n") + int(bool(text) and not text.endswith("\n"))
    counts = Counter(match.group() for match in re.finditer(r"[a-z]+", text.lower()))
    top = min(counts, key=lambda word: (-counts[word], word), default="-")

    print(f"lines: {lines}")
    print(f"words: {sum(counts.values())}")
    print(f"top: {top} {counts[top]}")


if __name__ == "__main__":
    main()
