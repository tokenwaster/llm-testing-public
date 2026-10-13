"""Count lines and ASCII words in a text file."""

import re
import sys
from collections import Counter
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    try:
        with Path(sys.argv[1]).open(encoding="utf-8", newline="") as source:
            text = source.read()
    except (OSError, UnicodeError) as error:
        print(str(error), file=sys.stderr)
        return 1

    lines = text.count("\n") + int(bool(text) and not text.endswith("\n"))
    counts = Counter(re.findall(r"[a-z]+", text.lower()))
    word, count = min(counts.items(), key=lambda item: (-item[1], item[0])) if counts else ("-", 0)
    print(f"lines: {lines}")
    print(f"words: {sum(counts.values())}")
    print(f"top: {word} {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
