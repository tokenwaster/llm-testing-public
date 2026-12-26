import sys
import re

path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    text = f.read()

lines = text.count("\n") if text else 0
if text and not text.endswith("\n"):
    lines = text.count("\n") + 1
elif text:
    lines = text.count("\n")

words = re.findall(r'[a-z]+', text.lower())

freq = {}
for w in words:
    freq[w] = freq.get(w, 0) + 1

if freq:
    top_word = min(freq, key=lambda w: (-freq[w], w))
    top_count = freq[top_word]
else:
    top_word = "-"
    top_count = 0

print(f"lines: {lines}")
print(f"words: {len(words)}")
print(f"top: {top_word} {top_count}")
