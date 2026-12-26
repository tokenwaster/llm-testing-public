import sys, textstats

def safe(s):
    return s.encode("ascii", "backslashreplace").decode("ascii")

tests = [
    "a\u00a0b",
    "\u3000word",
    "word\u2003word",
    "\x0b\x0c\rword",
    "\r\nword\r\n",
    "foo\u00adi\u00adb",
    "\u0130stanbul",
    "hello\u00adworld",
    "caf\u00e9 CAFE",
    "\u201chello\u201d",
    "a\u0301word",   # combining
]
for t in tests:
    try:
        print(safe(repr(t)), textstats.summarize(t))
    except Exception as e:
        print(safe(repr(t)), "RAISED", type(e).__name__)
