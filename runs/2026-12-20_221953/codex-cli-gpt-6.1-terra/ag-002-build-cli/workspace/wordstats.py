import re
import sys
from collections import Counter
from pathlib import Path


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)
    top = min(counts, key=lambda word: (-counts[word], word)) if counts else None
    lines = text.count("\n") + bool(text and not text.endswith("\n"))
    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {top} {counts[top]}" if top is not None else "top: - 0")


if __name__ == "__main__":
    main()
