import re
import sys
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace", newline="") as f:
        text = f.read()
    lines = len(text.split("\n"))
    if text.endswith("\n") or text == "":
        lines -= 1
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)
    if counts:
        word, count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    else:
        word, count = "-", 0
    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {word} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
