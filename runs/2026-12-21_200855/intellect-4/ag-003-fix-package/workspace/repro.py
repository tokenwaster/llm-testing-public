import textstats

cases = [
    "Hello world",
    "Dog. dog DOG!",
    "a\tb\nc",
    "  multiple   spaces  ",
    "... !!! ???",
    "",
    "   ",
    "Hello, world.",
    "don't stop",
    "One two three four",
    "a.b.c",
]
for c in cases:
    try:
        print(repr(c), "->", textstats.summarize(c))
    except Exception as e:
        print(repr(c), "-> RAISED", type(e).__name__, e)
