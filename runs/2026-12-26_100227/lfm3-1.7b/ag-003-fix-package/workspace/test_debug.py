import sys
sys.path.insert(0, 'textstats')
from textstats import summarize

tests = [
    "Hello world",
    "Dog. dog",
    "",
    "   \t\n  ",
    "It's a test!",
]
for t in tests:
    print(repr(t), '->', summarize(t))
