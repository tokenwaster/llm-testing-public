"""In-process tests for wordstats.py (the sandbox does not allow spawning subprocesses).

Each case writes real bytes to a file and runs wordstats.main() with the same
argv the command line would produce, capturing stdout/stderr.
"""
import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import wordstats  # noqa: E402

CASES = [
    # (name, file bytes, expected stdout)
    ("sample", b"The quick brown fox.\nThe lazy dog; the END!\n",
     "lines: 2\nwords: 9\ntop: the 3\n"),
    ("no trailing newline", b"one two\nthree", "lines: 2\nwords: 3\ntop: one 1\n"),
    ("empty file", b"", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("only newline", b"\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("blank lines", b"a\n\n\nb\n", "lines: 4\nwords: 2\ntop: a 1\n"),
    ("no words", b"123 456\n!!! ___\n", "lines: 2\nwords: 0\ntop: - 0\n"),
    ("tie alphabetical", b"pear apple pear apple zebra\n",
     "lines: 1\nwords: 5\ntop: apple 2\n"),
    ("separators", b"foo_bar baz2qux don't e-mail\n",
     "lines: 1\nwords: 8\ntop: bar 1\n"),
    ("case folding", b"Word WORD word wOrD other\n", "lines: 1\nwords: 5\ntop: word 4\n"),
    ("crlf", b"a b\r\nc a\r\n", "lines: 2\nwords: 4\ntop: a 2\n"),
    ("non-ascii separates", "caf\u00e9 na\u00efve caf\n".encode("utf-8"),
     "lines: 1\nwords: 4\ntop: caf 2\n"),
    ("invalid utf-8", b"abc\xff\xfeabc x\n", "lines: 1\nwords: 3\ntop: abc 2\n"),
    ("form feed is not a line break", b"a\x0cb\x0bc\n", "lines: 1\nwords: 3\ntop: a 1\n"),
]


def run(args):
    """Run the tool's main() as the CLI would; return (rc, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = wordstats.main(["wordstats.py"] + args)
    return rc, out.getvalue(), err.getvalue()


def main():
    failed = 0
    path = os.path.join(HERE, "_case.tmp")
    for name, data, expected in CASES:
        with open(path, "wb") as f:
            f.write(data)
        try:
            rc, out, err = run([path])
        finally:
            os.remove(path)
        ok = out == expected and rc == 0 and err == ""
        failed += not ok
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
        if not ok:
            print("   expected: %r\n   got:      %r (rc=%r, stderr=%r)" % (expected, out, rc, err))

    rc, out, err = run([])
    ok = rc != 0 and out == "" and err != ""
    failed += not ok
    print("%s  no arguments -> usage error" % ("PASS" if ok else "FAIL"))

    rc, out, err = run([os.path.join(HERE, "does-not-exist.txt")])
    ok = rc != 0 and out == "" and err != ""
    failed += not ok
    print("%s  missing file -> clean error" % ("PASS" if ok else "FAIL"))

    print("\n%d failed" % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
