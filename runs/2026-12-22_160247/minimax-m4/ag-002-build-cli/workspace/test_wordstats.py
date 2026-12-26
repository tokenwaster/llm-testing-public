import io
import os
import sys
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wordstats

HERE = os.path.dirname(os.path.abspath(__file__))

CASES = [
    ("empty", b"", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("only separators", b"123 -- __ ..\n\n", "lines: 2\nwords: 0\ntop: - 0\n"),
    ("no trailing newline", b"one two\nthree", "lines: 2\nwords: 3\ntop: one 1\n"),
    ("trailing newline", b"one two\nthree\n", "lines: 2\nwords: 3\ntop: one 1\n"),
    ("double trailing newline", b"one\n\n", "lines: 2\nwords: 1\ntop: one 1\n"),
    ("only newline", b"\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("tie alphabetical", b"b a c b a c", "lines: 1\nwords: 6\ntop: a 2\n"),
    ("tie with higher counts", b"zz yy yy zz xx xx zz yy",
     "lines: 1\nwords: 8\ntop: yy 3\n"),
    ("case folding", b"Foo FOO foo BAR bar", "lines: 1\nwords: 5\ntop: foo 3\n"),
    ("digits and underscores split", b"abc123def_ghi", "lines: 1\nwords: 3\ntop: abc 1\n"),
    ("non-ascii letters separate", "caf\u00e9 na\u00efve".encode("utf-8"),
     "lines: 1\nwords: 3\ntop: caf 1\n"),
    ("unicode lowercases to ascii", "\u212a x".encode("utf-8"),
     "lines: 1\nwords: 2\ntop: k 1\n"),
    ("crlf", b"a b\r\nc\r\n", "lines: 2\nwords: 3\ntop: a 1\n"),
    ("leading and inner blank lines", b"\n\na\n\nb\n", "lines: 5\nwords: 2\ntop: a 1\n"),
]

failures = 0
for name, content, expected in CASES:
    path = os.path.join(HERE, "_case_%s.txt" % name.replace(" ", "_"))
    with open(path, "wb") as fh:
        fh.write(content)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = wordstats.main(["wordstats.py", path])
        actual = buf.getvalue()
        ok = (actual == expected and rc == 0)
        failures += 0 if ok else 1
        print("%s %-30s expected=%r actual=%r rc=%d" %
              ("ok  " if ok else "FAIL", name, expected, actual, rc))
    finally:
        os.remove(path)

# sample file used for the manual command-line run
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    rc = wordstats.main(["wordstats.py", os.path.join(HERE, "sample.txt")])
sample_out = buf.getvalue()
sample_expected = "lines: 6\nwords: 32\ntop: hello 5\n"
ok = sample_out == sample_expected and rc == 0
failures += 0 if ok else 1
print("%s sample.txt -> %r rc=%d" % ("ok  " if ok else "FAIL", sample_out, rc))

# error paths: nothing on stdout, non-zero exit
buf = io.StringIO()
err = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
    rc = wordstats.main(["wordstats.py", os.path.join(HERE, "does-not-exist.txt")])
print("missing-file rc=%d stdout=%r" % (rc, buf.getvalue()))

buf = io.StringIO()
err = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
    rc = wordstats.main(["wordstats.py"])
print("no-args rc=%d stdout=%r stderr=%r" % (rc, buf.getvalue(), err.getvalue()))

print("failures:", failures)
sys.exit(1 if failures else 0)
