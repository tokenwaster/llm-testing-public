import sys
sys.path.insert(0, '.')
from textstats import summarize

# Test cases from spec

# 1. Normal case
result = summarize("Dog. and dog are the same word.")
print("Test 1:", result)
# Expected: words=6, unique=5, avg_len=3.166... 

# 2. Case insensitivity
result = summarize("Dog. dog.")
print("Test 2:", result)
# Expected: words=2, unique=1, avg_len=3.0

# 3. Empty input
result = summarize("")
print("Test 3:", result)
# Expected: {"words": 0, "unique": 0, "avg_len": 0.0}

# 4. Only punctuation
result = summarize("... !!!")
print("Test 4:", result)
# Expected: {"words": 0, "unique": 0, "avg_len": 0.0}

# 5. Multiple spaces/tabs/newlines
result = summarize("Hello    world\n\ntest")
print("Test 5:", result)
# Expected: words=3, unique=3, avg_len=4.666...

# 6. Punctuation at start/end of words
result = summarize('"Hello" and "world".')
print("Test 6:", result)
# Expected: words=3, unique=3, avg_len=5.0

# 7. Tokens that are only punctuation
result = summarize("... ... !!!")
print("Test 7:", result)
# Expected: {"words": 0, "unique": 0, "avg_len": 0.0}

# 8. Mixed: punctuation, words, empty tokens
result = summarize("  a  b  c  ")
print("Test 8:", result)
# Expected: words=3, unique=3, avg_len=3.0

# Let's check each test individually
print("\n--- Detailed Tests ---")
print("Test 1:", summarize("Dog. and dog are the same word."))
print("Test 2:", summarize("Dog. dog."))
print("Test 3:", summarize(""))
print("Test 4:", summarize("... !!!"))
print("Test 5:", summarize("Hello    world\n\ntest"))
print("Test 6:", summarize('"Hello" and "world".'))
print("Test 7:", summarize("... ... !!!"))
print("Test 8:", summarize("  a  b  c  "))
