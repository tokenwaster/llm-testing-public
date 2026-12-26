import sys
import re


def main():
    if len(sys.argv) < 2:
        return
    filename = sys.argv[1]
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    lines = len(content.splitlines())
    text_lower = content.lower()
    words = re.findall(r'[a-z]+', text_lower)
    word_count = len(words)

    if word_count == 0:
        print("lines: %d" % lines)
        print("words: 0")
        print("top: - 0")
        return

    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1

    # Most frequent, tie broken alphabetically (smallest word first).
    top_word, top_count = min(freq.items(), key=lambda item: (-item[1], item[0]))

    print("lines: %d" % lines)
    print("words: %d" % word_count)
    print("top: %s %d" % (top_word, top_count))


if __name__ == "__main__":
    main()
