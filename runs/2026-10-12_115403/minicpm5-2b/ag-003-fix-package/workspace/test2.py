import sys
sys.path.insert(0, "textstats")
from textstats import summarize
from textstats.helpers import clean, tokenize

print(tokenize("... --- !!?"))
for t in tokenize("... --- !!?"):
    print(repr(t), repr(clean(t)))
