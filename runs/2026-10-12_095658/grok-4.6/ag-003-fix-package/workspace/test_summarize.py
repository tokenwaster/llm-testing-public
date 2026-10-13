from textstats import summarize


def check(text, expected):
    got = summarize(text)
    assert got == expected, f"{text!r}: expected {expected}, got {got}"


check("", {"words": 0, "unique": 0, "avg_len": 0.0})
check("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0})
check("...", {"words": 0, "unique": 0, "avg_len": 0.0})
check("!!! ???", {"words": 0, "unique": 0, "avg_len": 0.0})
check("hello", {"words": 1, "unique": 1, "avg_len": 5.0})
check("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0})
check("Hello,\tworld!\nHello", {"words": 3, "unique": 2, "avg_len": round((5 + 5 + 5) / 3, 2)})
check("a  b   c", {"words": 3, "unique": 3, "avg_len": 1.0})
check("Don't.", {"words": 1, "unique": 1, "avg_len": 5.0})  # Don't -> Don't stripped trailing . -> don't
check("(hello)", {"words": 1, "unique": 1, "avg_len": 5.0})
check("ab cd e", {"words": 3, "unique": 3, "avg_len": round((2 + 2 + 1) / 3, 2)})
print("all passed")
print(summarize("Don't."))
print(summarize("Hello,\tworld!\nHello"))
