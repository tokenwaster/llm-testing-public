import contextlib
import importlib.util
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "wordstats.py")

spec = importlib.util.spec_from_file_location("wordstats", TOOL)
wordstats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wordstats)

CASES = [
    # (raw bytes, expected stdout)
    (b"The quick brown fox, the lazy dog.\nBanana apple banana APPLE the_fox 42cats\n\nDon't stop: the end\n",
     "lines: 4\nwords: 19\ntop: the 4\n"),
    (b"", "lines: 0\nwords: 0\ntop: - 0\n"),
    (b"123 !!! __\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    (b"b a b a", "lines: 1\nwords: 4\ntop: a 2\n"),
    (b"zeta alpha\nzeta alpha", "lines: 2\nwords: 4\ntop: alpha 2\n"),
    (b"one\r\ntwo\r\none\r\n", "lines: 3\nwords: 3\ntop: one 2\n"),
    (b"\n\n", "lines: 2\nwords: 0\ntop: - 0\n"),
    (b"a1b_c-d\n", "lines: 1\nwords: 4\ntop: a 1\n"),
]

failed = 0
for i, (raw, expected) in enumerate(CASES):
    fd, path = tempfile.mkstemp(suffix=".txt")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = wordstats.main(["wordstats.py", path])
        out = buf.getvalue()
        ok = out == expected and rc == 0
        print("case %d: %s" % (i, "ok" if ok else "FAIL"))
        if not ok:
            failed += 1
            print("  expected: %r" % expected)
            print("  got:      %r (rc=%r)" % (out, rc))
    finally:
        os.remove(path)

print("failed: %d" % failed)
sys.exit(1 if failed else 0)
