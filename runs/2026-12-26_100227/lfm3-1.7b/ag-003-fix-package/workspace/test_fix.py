import sys
sys.path.insert(0, 'textstats')
from textstats import summarize

# Test cases
print(summarize("Hello world"))  # words=2, unique=2 (hello, world), avg_len=(5+5)/2=5.0
print(summarize("Dog. dog"))     # cleaned: "Dog" and "dog" -> lowercased distinct => 1 unique? Let's see.
print(summarize(""))             # empty -> {"words":0,"unique":0,"avg_len":0.0}
print(summarize("   \t\n  "))    # only whitespace -> no words
print(summarize("It's a test!")) # punctuation stripped: "It", "s"? Wait tokenize splits by space, so "It's" is one token; clean strips leading/trailing punctuation from both ends. "It's" -> strip PUNCT (which includes apostrophe) => "Its"? Actually strip removes characters in PUNCT from both ends. For "It's", the apostrophe is in middle, not at ends, so remains "It's". Hmm need to handle case-insensitive and stripping punctuation only leading/trailing. So "It's" -> "It's". Then lowercased => "it's". But we also need to ignore tokens that are only punctuation. Let me just run.
