import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textstats import summarize

# Test cases
print(summarize("Hello world"))  # words=2, unique=2 (hello, world), avg_len=(5+5)/2=5.0
print(summarize("Dog. dog"))     # case-insensitive, punctuation stripped -> "dog", "dog" => words=1? Let's see.
print(summarize("  \t\n   "))    # no words -> {"words":0,"unique":0,"avg_len":0.0}
print(summarize("!@#$%"))        # only punctuation -> 0
print(summarize("One, two; three."))  # words=3? Let's check.
