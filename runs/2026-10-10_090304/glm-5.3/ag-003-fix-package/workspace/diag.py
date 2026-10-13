import inspect
import textstats.core as c
import textstats.helpers as h

print("core file:", c.__file__)
print(inspect.getsource(c.summarize))
print("helpers file:", h.__file__)
print(inspect.getsource(h.tokenize))
print(inspect.getsource(h.clean))
print("clean -- :", repr(h.clean("--")))
print("clean '...':", repr(h.clean("...")))
print("clean '()':", repr(h.clean("()")))
print("tokenize ws:", h.tokenize("   \t\n  "))
