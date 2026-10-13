import sys
import re
from collections import Counter

def main():
    if len(sys.argv) < 2:
        print("Usage: python wordstats.py <path-to-text-file>")
        sys.exit(1)
    path = sys.argv[1]
    try:
        with open(path, 'r') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)
    
    lines = len(content.splitlines())
    words = re.findall(r'[a-z]+', content.lower())
    total_words = len(words)
    
    if total_words == 0:
        top_line = "top: - 0"
    else:
        counter = Counter(words)
        max_count = max(counter.values())
        candidates = [word for word, count in counter.items() if count == max_count]
        top_word = min(candidates)
        top_line = f"top: {top_word} {max_count}"
    
    print(f"lines: {lines}")
    print(f"words: {total_words}")
    print(top_line)

if __name__ == '__main__':
    main()
