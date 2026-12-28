import sys, os
sys.path.insert(0, os.getcwd())
import textstats

print(textstats.summarize("Hello world"))
print(textstats.summarize("Dog. dog"))
print(textstats.summarize("   "))
print(textstats.summarize("one,two;three"))  # tokenize splits by space only -> "one,two;three" is one token