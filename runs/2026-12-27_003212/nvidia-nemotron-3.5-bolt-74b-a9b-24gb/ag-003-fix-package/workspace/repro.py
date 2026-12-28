from textstats import summarize

# Test 1: whitespace splitting (tabs/newlines/multiple spaces)
t = "hello   world\nfoo\tbar"
r = summarize(t)
print("Test1 (whitespace):", r)
assert r["words"] == 4, r

# Test 2: case-insensitive unique, punctuation stripping
t = "Dog. dog dog,"
r = summarize(t)
print("Test2 (case/punct):", r)
assert r["words"] == 3, r
assert r["unique"] == 1, r  # Dog. dog dog, -> all "dog"

# Test 3: punctuation-only token not counted
t = "hello ... world"
r = summarize(t)
print("Test3 (punct-only):", r)
assert r["words"] == 2, r
assert r["unique"] == 2, r

# Test 4: empty input
t = ""
r = summarize(t)
print("Test4 (empty):", r)
assert r == {"words": 0, "unique": 0, "avg_len": 0.0}, r

# Test 5: avg_len rounding
t = "hi bye"
r = summarize(t)
print("Test5 (avg_len):", r)
assert r["avg_len"] == 2.5, r

# Test 6: whitespace-only input (no words)
t = "   \n\t  "
r = summarize(t)
print("Test6 (whitespace only):", r)
assert r == {"words": 0, "unique": 0, "avg_len": 0.0}, r

print("All passed!")
