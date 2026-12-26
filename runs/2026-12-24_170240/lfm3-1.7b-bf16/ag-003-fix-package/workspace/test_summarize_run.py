import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'textstats'))
from textstats.core import summarize

print("Test 1:", summarize("Hello world"))
print("Test 2:", summarize("Dog. dog"))
print("Test 3:", summarize("  \t\n  "))
print("Test 4:", summarize(""))
