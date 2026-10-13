from textstats import summarize

cases = [
    "",
    "   \t\n  ",
    "Dog. dog DOG",
    "hello\tworld\nhello",
    "one two three",
    "... !!! ???",
    "The quick-brown (fox) jumps; over the lazy dog's",
    "a  bb  ccc",
]

for c in cases:
    try:
        print(repr(c), "->", summarize(c))
    except Exception as e:
        print(repr(c), "-> RAISED", type(e).__name__, e)
