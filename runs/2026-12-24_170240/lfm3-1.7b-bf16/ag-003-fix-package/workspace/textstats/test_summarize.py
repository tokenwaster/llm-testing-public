import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textstats.core import summarize

# Test cases
print(summarize("Hello world"))  # words=2, unique=2 (hello, world), avg_len=(5+5)/2=5.0
print(summarize("Dog. dog"))     # case-insensitive, punctuation stripped -> "dog","dog" => words=2? Wait: "Dog." and "dog" are same word.
# Let's see: tokenize splits by space -> ["Dog.", "dog"]; clean strips punctuation -> "Dog" and "dog"; lower -> "dog","dog"
# So cleaned = ["Dog", "dog"], both non-empty. words list includes both? The spec says unique is number of distinct words case-insensitive ignoring leading/trailing punctuation, token that only punctuation doesn't count.
# For "Dog." -> clean returns "Dog" (strip punctuation from ends). So it's a word.
# So words = ["Dog", "dog"] => len=2, unique = 1 (set of lowercased: {"dog"})
# avg_len = sum(len("Dog")+len("dog")) / 2 = (3+3)/2 = 3.0
print(summarize("  \t\n  ") )   # empty -> words=0, unique=0, avg_len=0.0
