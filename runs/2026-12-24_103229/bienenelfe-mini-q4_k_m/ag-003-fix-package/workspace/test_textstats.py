import sys
sys.path.insert(0, '.')
from textstats import summarize

print(summarize("Dog. dog, cat!"))
print(summarize(""))
print(summarize("   \n\t"))
print(summarize("Hello, hello; world? ..."))
print(summarize("PUNCT... Punctuation."))
