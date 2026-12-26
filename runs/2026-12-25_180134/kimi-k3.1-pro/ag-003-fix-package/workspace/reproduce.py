from textstats import summarize

cases = [
    "Dog. dog",
    "one\ttwo\nthree   four",
    "",
    "... ,!?",
]
for text in cases:
    print(repr(text), "->", summarize(text))
