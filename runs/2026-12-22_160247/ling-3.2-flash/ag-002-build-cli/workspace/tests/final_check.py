import io, os, runpy, sys
from collections import Counter
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run_tool(path):
    old_argv, old_out = sys.argv, sys.stdout
    sys.argv = ["wordstats.py", path]
    buf = io.StringIO(); sys.stdout = buf
    try: runpy.run_path(os.path.join(WS, "wordstats.py"), run_name="__main__")
    finally: sys.stdout = old_out; sys.argv = old_argv
    return buf.getvalue()

# 1) ASCII-only confirmation
import re
print("ascii-split of 'café naïve':", re.findall(r'[a-z]+', "café naïve".lower()))

# 2) \r\n semantics (raw bytes kept; \r is just a word separator)
with open(os.path.join(WS, "tests/crlf.txt"), "rb") as fh: raw = fh.read()
print("crlf raw:", raw)
print("crlf result:", repr(run_tool("tests/crlf.txt")))

# 3) no newline at all
p = os.path.join(WS, "tests/no_nl_at_all.txt")
open(p, "w").write("alpha beta alpha")
print("no-nl:", repr(run_tool(p)), "expect lines: 1")

# 4) leading newline then words
p2 = os.path.join(WS, "tests/nl_then_words.txt")
open(p2, "w").write("\nzz zz\n")
print("nl-then-words:", repr(run_tool(p2)), "expect lines: 2")

# 5) 50k-line sanity
p3 = os.path.join(WS, "tests/big.txt")
words = ["alpha", "beta", "gamma", "delta"]
with open(p3, "w") as fh:
    for i in range(50000):
        fh.write(" ".join(words[(i + j) % 4] for j in range(4)) + "\n")
print("big:", repr(run_tool(p3)))

# 6) file with BOM (utf-8-sig scenario) - BOM is not a letter so it just separates
p4 = os.path.join(WS, "tests/bom.txt")
open(p4, "wb").write(b"\xef\xbb\xbfhello hello world\n")
print("bom:", repr(run_tool(p4)))

# 7) lone \r line endings (old Mac) - no \n => 1 line per spec
p5 = os.path.join(WS, "tests/mac.txt")
open(p5, "wb").write(b"one two\rthree four\r")
print("mac-\\r:", repr(run_tool(p5)))
