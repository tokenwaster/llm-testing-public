from textstats import summarize

cases = [
    "",
    "   \t\n  ",
    "Dog. dog DOG",
    "hello\tworld\nfoo  bar",
    "... --- !!!",
    "Hello, world!",
]
for c in cases:
    try:
        print(repr(c), "->", summarize(c))
    except Exception as e:
        print(repr(c), "-> RAISED", type(e).__name__, e)
