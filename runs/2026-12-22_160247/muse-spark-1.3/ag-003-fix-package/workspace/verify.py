from textstats import summarize
r = summarize("hello\tworld\nfoo  bar")
assert r == {"words": 4, "unique": 4, "avg_len": 4.0}, r
print("whitespace OK:", r)
assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("   \t\n  ") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize('Dog. dog "DOG,"') == {"words": 3, "unique": 1, "avg_len": 3.0}
assert summarize("hello ... world !!") == {"words": 2, "unique": 2, "avg_len": 5.0}
print("all good")
