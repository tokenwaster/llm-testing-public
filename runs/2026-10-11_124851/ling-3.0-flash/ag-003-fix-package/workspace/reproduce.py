import textstats

# Test 1: basic
print("Test 1:", textstats.summarize("Hello world hello"))
# Expected: words=3, unique=2, avg_len=5.0

# Test 2: tabs, newlines, multiple spaces
print("Test 2:", textstats.summarize("hello\tworld\n\nfoo  bar"))
# Expected: words=4, unique=4, avg_len=4.0

# Test 3: punctuation stripping
print("Test 3:", textstats.summarize('Dog. dog "cat"'))
# Expected: words=3, unique=2, avg_len=3.0

# Test 4: only punctuation tokens
print("Test 4:", textstats.summarize("... !!!"))
# Expected: {"words": 0, "unique": 0, "avg_len": 0.0}

# Test 5: empty input
print("Test 5:", textstats.summarize(""))
# Expected: {"words": 0, "unique": 0, "avg_len": 0.0}

# Test 6: avg_len rounding
print("Test 6:", textstats.summarize("a bb ccc"))
# Expected: words=3, unique=3, avg_len=2.0
