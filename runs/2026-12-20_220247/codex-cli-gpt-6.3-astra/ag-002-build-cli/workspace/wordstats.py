import re
import sys
from collections import Counter
from pathlib import Path


def main(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = text.count("\n") + int(bool(text) and not text.endswith("\n"))
    counts = Counter(re.findall(r"[a-z]+", text.lower()))
    top = min(counts, key=lambda word: (-counts[word], word), default="-")

    print(f"lines: {lines}")
    print(f"words: {sum(counts.values())}")
    print(f"top: {top} {counts[top]}")


if __name__ == "__main__":
    main(sys.argv[1])
