import sys
import re
import collections

def main():
    if len(sys.argv) < 2:
        print("lines: 0")
        print("words: 0")
        print("top: - 0")
        return
    path = sys.argv[1]
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = len(content.splitlines())
    lower_text = content.lower()
    words = re.findall(r'[a-z]+', lower_text)
    word_count = len(words)
    if word_count == 0:
        print(f"lines: {lines}")
        print(f"words: {word_count}")
        print("top: - 0")
    else:
        counts = collections.Counter(words)
        top_word = min(counts.items(), key=lambda item: (-item[1], item[0]))[0]
        top_count = counts[top_word]
        print(f"lines: {lines}")
        print(f"words: {word_count}")
        print(f"top: {top_word} {top_count}")

if __name__ == "__main__":
    main()
