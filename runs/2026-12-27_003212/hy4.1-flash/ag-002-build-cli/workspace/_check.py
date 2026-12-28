import contextlib
import io
import wordstats

cases = [
    ("sample.txt", "Hello, World!\nhello hello_there 123 WORLD\nThe quick brown fox.\nbeta alpha beta, alpha\n",
     "lines: 4\nwords: 14\ntop: hello 3\n"),
    ("empty.txt", "", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("nowords.txt", "123 !!! ___\n  \n", "lines: 2\nwords: 0\ntop: - 0\n"),
    ("nonewline.txt", "a b a", "lines: 1\nwords: 3\ntop: a 2\n"),
    ("ties.txt", "zebra apple\napple zebra\n", "lines: 2\nwords: 4\ntop: apple 2\n"),
    ("utf8.txt", "café naïve\nCAFÉ\n", "lines: 2\nwords: 4\ntop: caf 2\n"),
    ("crlf.txt", "one two\r\nthree\r\n", "lines: 2\nwords: 3\ntop: one 1\n"),
]
for name, content, expected in cases:
    with open(name, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = wordstats.main([name])
    out = buf.getvalue()
    assert rc == 0 and out == expected, (name, repr(out), repr(expected))
    print(f"{name}: OK")
