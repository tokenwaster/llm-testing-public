from textstats import summarize

assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize(" \t\n\r\v\f ") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("... !!! ()\"\" ' ,;:!?") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("hello world") == {"words": 2, "unique": 2, "avg_len": 5.0}
assert summarize("Dog. dog DOG!") == {"words": 3, "unique": 1, "avg_len": 3.0}
assert summarize("a\tb\nc   d") == {"words": 4, "unique": 4, "avg_len": 1.0}
assert summarize("(Hello), world!") == {"words": 2, "unique": 2, "avg_len": 5.0}
assert summarize('"Hi!" (hi) ... HI?') == {"words": 3, "unique": 1, "avg_len": 2.0}
assert summarize("don't can't") == {"words": 2, "unique": 2, "avg_len": 5.0}
assert summarize("ab abc") == {"words": 2, "unique": 2, "avg_len": 2.5}
assert summarize("a bb") == {"words": 2, "unique": 2, "avg_len": 1.5}
assert summarize("x" * 3 + " " + "y" * 4)["avg_len"] == 3.5
assert isinstance(summarize("")["avg_len"], float)
print("all assertions passed")
