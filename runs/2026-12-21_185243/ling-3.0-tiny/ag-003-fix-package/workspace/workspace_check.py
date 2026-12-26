import sys
sys.path.insert(0, '.')
from textstats import summarize

# Test cases from spec

# 1. Normal case
result = summarize("Dog. and dog are the same word.")
print("Test 1:", result)
# Expected: words=6, unique=5 (dog, and, are, the, same), avg_len=3.0
# "Dog." -> dog (5), "and" (3), "dog" (3), "are" (3), "the" (3), "same" (4)
# total len = 5+3+3+3+3+4 = 21, avg = 21/6 = 3.5
# Wait, let me recalculate:
# "Dog." stripped -> "Dog" (3)
# "and" -> "and" (3)
# "dog" -> "dog" (3)
# "are" -> "are" (3)
# "the" -> "the" (3)
# "same" -> "same" (4)
# total = 3+3+3+3+3+4 = 19, avg = 19/6 = 3.166...

# 2. Case insensitivity
result = summarize("Dog. dog.")
print("Test 2:", result)
# words=2, unique=1, avg_len=3.0 (both "Dog" and "dog" strip to "dog", len=3)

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
# Expected: words=3, unique=3, avg_len=5.0 (5+5+4 = 14, 14/3 = 4.666...)

# 6. Punctuation at start/end of words
result = summarize('"Hello" and "world".')
print("Test 6:", result)
# Expected: words=3, unique=3, avg_len=5.0 (hello=5, and=3, world=5)

# 7. Tokens that are only punctuation
result = summarize("... ... !!!")
print("Test 7:", result)
# Expected: {"words": 0, "unique": 0, "avg_len": 0.0}

# 8. Mixed: punctuation, words, empty tokens
result = summarize("  a  b  c  ")
print("Test 8:", result)
# Expected: words=3, unique=3, avg_len=3.0

# Let me run all tests and see failures
print("\n--- All Tests ---")
print("Test 1:", summarize("Dog. and dog are the same word."))
print("Test 2:", summarize("Dog. dog."))
print("Test 3:", summarize(""))
print("Test 4:", summarize("... !!!"))
print("Test 5:", summarize("Hello    world\n\ntest"))
print("Test 6:", summarize('"Hello" and "world".'))
print("Test 7:", summarize("... ... !!!"))
print("Test 8:", summarize("  a  b  c  "))
