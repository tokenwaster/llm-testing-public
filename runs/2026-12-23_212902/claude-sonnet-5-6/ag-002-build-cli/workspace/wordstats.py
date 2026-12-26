import re
import sys
from collections import Counter


def main():
    if len(sys.argv) != 2:
        print("usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], "rb") as f:
            # latin-1 maps every byte, so non-UTF-8 input cannot fail.
            text = f.read().decode("latin-1")
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
    # bytes.lower() only lowercases ASCII, so no Unicode char can turn into a-z.
    words = re.findall("[a-z]+", text.encode("latin-1").lower().decode("latin-1"))
    counts = Counter(words)
    word, count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]), default=("-", 0))

    print(f"lines: {lines}")
    print(f"words: {len(words)}")
    print(f"top: {word} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
