import argparse
import re
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Count lines and words in a text file.")
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    text = args.path.read_text(encoding="utf-8")
    lines = text.count("\n") + int(bool(text) and not text.endswith("\n"))
    counts = Counter(re.findall(r"[a-z]+", text.lower()))
    top = min(counts, key=lambda word: (-counts[word], word), default="-")

    print(f"lines: {lines}")
    print(f"words: {counts.total()}")
    print(f"top: {top} {counts[top]}")


if __name__ == "__main__":
    main()
