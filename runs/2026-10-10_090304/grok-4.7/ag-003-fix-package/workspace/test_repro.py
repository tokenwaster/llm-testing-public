from textstats import summarize

cases = [
    "",
    "   \n\t  ",
    "Hello world",
    "Dog. dog DOG",
    "Hello, world! Hello?",
    "a\tb\nc  d",
    "... !!!",
    "It's a test.",
    'Say "Hi" hi',
    "(hello) hello.",
]

for c in cases:
    try:
        print(repr(c), "->", summarize(c))
    except Exception as e:
        print(repr(c), "RAISED", type(e).__name__, e)
