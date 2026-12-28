import sys
sys.path.insert(0, '/workspace')
from textstats import summarize

# Test 1: basic whitespace handling (tabs, newlines, multiple spaces)
text1 = "hello\tworld\nfoo   bar"
result1 = summarize(text1)
print(f"Test 1 - basic whitespace: {result1}")
# Expected: words=4, unique=4, avg_len=4.0 (hello=5, world=5, foo=3, bar=3 -> avg 4.0)

# Test 2: case-insensitive unique
text2 = "Dog dog DOG"
result2 = summarize(text2)
print(f"Test 2 - case insensitive: {result2}")
# Expected: words=3, unique=1, avg_len=3.0

# Test 3: punctuation stripping
text3 = "Dog. dog!"
result3 = summarize(text3)
print(f"Test 3 - punctuation: {result3}")
# Expected: words=2, unique=1, avg_len=3.0

# Test 4: only punctuation should not count
text4 = ".,;:!?'\"()"
result4 = summarize(text4)
print(f"Test 4 - only punctuation: {result4}")
# Expected: words=0, unique=0, avg_len=0.0

# Test 5: empty input
text5 = ""
result5 = summarize(text5)
print(f"Test 5 - empty: {result5}")
# Expected: words=0, unique=0, avg_len=0.0

# Test 6: avg_len with rounding
text6 = "hi there"
result6 = summarize(text6)
print(f"Test 6 - avg len: {result6}")
# Expected: words=2, unique=2, avg_len=3.0
