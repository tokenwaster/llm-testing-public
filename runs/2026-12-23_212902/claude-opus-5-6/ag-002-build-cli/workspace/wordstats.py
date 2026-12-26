"""Print line count, word count and most frequent word of a text file."""
import re
import sys
from collections import Counter


def stats(text):
    lines = text.count("\n")
    if text and not text.endswith("\n"):
        lines += 1
    counts = Counter(re.findall(r"[a-z]+", text.lower()))
    word, count = min(counts.items(), key=lambda wc: (-wc[1], wc[0]), default=("-", 0))
    return lines, sum(counts.values()), word, count


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8", errors="replace", newline="") as f:
            text = f.read()
    except OSError as e:
        print(f"wordstats: {e}", file=sys.stderr)
        return 1
    lines, total, word, count = stats(text)
    print(f"lines: {lines}")
    print(f"words: {total}")
    print(f"top: {word} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
