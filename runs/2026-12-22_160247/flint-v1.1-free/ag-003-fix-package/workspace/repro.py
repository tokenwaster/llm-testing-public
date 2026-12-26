from textstats import summarize

cases = [
    "Hello world",
    "Hello   world\tfoo\nbar",
    "Dog. dog DOG",
    "Hello, world! How are you?",
    "!!! ??? ...",
    "",
    "   ",
    "one two three",
    "a b c d",
]

for c in cases:
    try:
        print(repr(c), "->", summarize(c))
    except Exception as e:
        print(repr(c), "-> EXCEPTION", type(e).__name__, e)
