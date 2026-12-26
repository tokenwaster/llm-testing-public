import sys
import re
from collections import Counter

def main():
    path = sys.argv[1]
    with open(path, 'rb') as f:
        data = f.read().decode('utf-8', errors='replace')
    if data.endswith('\n'):
        line_text = data[:-1]
    else:
        line_text = data
    lines = line_text.count('\n') + 1 if line_text else (1 if data == '\n' else 0)
    if not data:
        lines = 0
    words = re.findall(r'[a-z]+', data.lower())
    print(f'lines: {lines}')
    print(f'words: {len(words)}')
    if not words:
        print('top: - 0')
    else:
        counts = Counter(words)
        best = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        print(f'top: {best[0]} {best[1]}')

if __name__ == '__main__':
    main()
