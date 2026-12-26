from textstats import summarize

print(summarize(""))
print(summarize("   "))
print(summarize("..."))
print(summarize("Dog. dog DOG"))
print(summarize("Hello,  world!\nHello\tworld"))
assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("...") == {"words": 0, "unique": 0, "avg_len": 0.0}
r = summarize("Dog. dog DOG")
assert r == {"words": 3, "unique": 1, "avg_len": 3.0}, r
r = summarize("Hello,  world!\nHello\tworld")
assert r == {"words": 4, "unique": 2, "avg_len": 5.0}, r
print("OK")
