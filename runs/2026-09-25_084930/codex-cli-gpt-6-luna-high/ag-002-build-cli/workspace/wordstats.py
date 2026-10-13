from collections import Counter
from pathlib import Path
import re
import sys


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: python {Path(sys.argv[0]).name} <path-to-text-file>")

    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    lines = len(text.split("\n")) - (1 if text.endswith("\n") else 0)
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)
    top, count = min(counts.items(), key=lambda item: (-item[1], item[0])) if counts else ("-", 0)

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {top} {count}")


if __name__ == "__main__":
    main()
