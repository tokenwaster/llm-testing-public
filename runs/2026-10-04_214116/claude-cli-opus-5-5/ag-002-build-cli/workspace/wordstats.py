import re
import sys
from collections import Counter


def main(argv):
    if len(argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8", errors="replace") as f:
        text = f.read()

    lines = text.count("\n") + (0 if text == "" or text.endswith("\n") else 1)
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    if counts:
        word, n = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        print(f"top: {word} {n}")
    else:
        print("top: - 0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
