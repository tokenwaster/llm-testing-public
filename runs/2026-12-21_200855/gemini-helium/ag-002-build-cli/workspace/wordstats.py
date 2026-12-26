import re
import sys
from collections import Counter


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-text-file>", file=sys.stderr)
        return 1

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    if not text:
        line_count = 0
    else:
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        line_count = len(lines)

    words = re.findall(r"[a-z]+", text.lower())
    word_count = len(words)

    if words:
        counts = Counter(words)
        top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0]))
    else:
        top_word, top_count = "-", 0

    print(f"lines: {line_count}")
    print(f"words: {word_count}")
    print(f"top: {top_word} {top_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
