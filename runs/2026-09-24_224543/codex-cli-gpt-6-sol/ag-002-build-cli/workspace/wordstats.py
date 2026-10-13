"""Print line and word statistics for a text file."""

import re
import sys
from collections import Counter
from pathlib import Path


def main() -> None:
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    line_count = text.count("\n") + int(bool(text) and not text.endswith("\n"))
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(words)
    top_word, top_count = min(
        counts.items(), key=lambda item: (-item[1], item[0]), default=("-", 0)
    )

    print(f"lines: {line_count}")
    print(f"words: {len(words)}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
