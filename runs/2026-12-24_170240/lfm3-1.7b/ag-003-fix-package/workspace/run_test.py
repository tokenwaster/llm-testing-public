import sys, os
sys.path.insert(0, 'textstats')
from textstats import summarize

print(summarize("Hello world"))
print(summarize("Dog. dog"))
print(summarize("  \t\n   "))
print(summarize("!@#$%"))
print(summarize("One, two; three."))
