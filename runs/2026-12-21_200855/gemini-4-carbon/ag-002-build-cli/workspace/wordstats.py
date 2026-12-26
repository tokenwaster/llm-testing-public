import collections
import re
import sys


def compute_stats(text: str) -> tuple[int, int, str, int]:
    if not text:
        num_lines = 0
    else:
        lines = text.split("\n")
        if lines[-1] == "":
            lines.pop()
        num_lines = len(lines)

    words = re.findall(r"[a-z]+", text.lower(), flags=re.ASCII)
    total_words = len(words)

    if not words:
        return num_lines, 0, "-", 0

    counts = collections.Counter(words)
    top_word, top_count = min(counts.items(), key=lambda item: (-item[1], item[0]))
    return num_lines, total_words, top_word, top_count


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python wordstats.py <path-to-text-file>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    num_lines, total_words, top_word, top_count = compute_stats(text)
    print(f"lines: {num_lines}")
    print(f"words: {total_words}")
    print(f"top: {top_word} {top_count}")


if __name__ == "__main__":
    main()
