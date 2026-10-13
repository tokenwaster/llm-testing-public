import re
import sys
from collections import Counter
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: python {Path(sys.argv[0]).name} <path-to-text-file>")

    text = Path(sys.argv[1]).read_text(encoding="utf-8").lower()
    words = re.findall(r"[a-z]+", text)
    counts = Counter(words)

    # Splitting on newline omits the extra empty item after a trailing newline.
    lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
    top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0])) if counts else ("-", 0)

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()

