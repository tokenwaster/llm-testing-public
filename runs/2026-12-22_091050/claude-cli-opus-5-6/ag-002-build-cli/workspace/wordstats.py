import re
import sys
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], "rb") as f:
            text = f.read().decode("utf-8", errors="replace")
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    lines = text.count("\n")
    if text and not text.endswith("\n"):
        lines += 1

    words = re.findall(r"[a-z]+", text.lower())
    top, count = "-", 0
    if words:
        top, count = min(Counter(words).items(), key=lambda kv: (-kv[1], kv[0]))

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {top} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
