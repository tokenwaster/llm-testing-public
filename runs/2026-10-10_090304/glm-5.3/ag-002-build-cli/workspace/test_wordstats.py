#!/usr/bin/env python3
"""Edge-case tests for wordstats.py (expectations verified by hand)."""

import os
import subprocess
import sys
import tempfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wordstats.py")

cases = [
    # (name, file content (bytes), expected stdout)
    ("basic", b"Hello, world! Hello_world again.\n",
     "lines: 1\nwords: 5\ntop: hello 2\n"),
    # "a", "", "", "b"
    ("blank lines", b"a\n\n\nb\n", "lines: 4\nwords: 2\ntop: a 1\n"),
    ("only newline", b"\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("only newlines", b"\n\n\n", "lines: 3\nwords: 0\ntop: - 0\n"),
    ("empty file", b"", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("no words", b"123 456 ... ---\n!!!\n", "lines: 2\nwords: 0\ntop: - 0\n"),
    ("no trailing newline", b"one two two", "lines: 1\nwords: 3\ntop: two 2\n"),
    ("single word no newline", b"word", "lines: 1\nwords: 1\ntop: word 1\n"),
    # "bB" is one maximal run of letters -> one word
    ("mixed case", b"A a A bB bb\n", "lines: 1\nwords: 5\ntop: a 3\n"),
    # stop occurs twice
    ("punct separators", b"don't stop-stop, it's_over\n",
     "lines: 1\nwords: 7\ntop: stop 2\n"),
    # caf, na, ve, r, sum ; tie at 1 -> alphabetically first is "caf"
    ("utf8 text", "café naïve RÉSUMÉ\n".encode("utf-8"),
     "lines: 1\nwords: 5\ntop: caf 1\n"),
    ("digits split", b"abc123def\n", "lines: 1\nwords: 2\ntop: abc 1\n"),
    ("crlf", b"alpha\r\nbeta\r\n", "lines: 2\nwords: 2\ntop: alpha 1\n"),
    ("trailing blank line", b"x\n\n", "lines: 2\nwords: 1\ntop: x 1\n"),
    ("tie alphabetical", b"zebra apple apple mango mango\n",
     "lines: 1\nwords: 5\ntop: apple 2\n"),
    ("all counts equal", b"b a c\n", "lines: 1\nwords: 3\ntop: a 1\n"),
]

failures = 0
for name, content, expected in cases:
    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as fh:
        fh.write(content)
        path = fh.name
    try:
        proc = subprocess.run(
            [sys.executable, TOOL, path], capture_output=True, text=True
        )
        got = proc.stdout
        ok = got == expected and proc.returncode == 0
        if not ok:
            failures += 1
        print("%s %-22s -> %r" % ("OK  " if ok else "FAIL", name, got))
        if not ok:
            print("        expected: %r  rc=%d stderr=%r"
                  % (expected, proc.returncode, proc.stderr))
    finally:
        os.unlink(path)

# error handling: nothing must be written to stdout
proc = subprocess.run([sys.executable, TOOL], capture_output=True, text=True)
print("no-arg exit code: %d, stdout empty: %s"
      % (proc.returncode, proc.stdout == ""))
proc = subprocess.run([sys.executable, TOOL, "/no/such/file.txt"],
                      capture_output=True, text=True)
print("missing-file exit code: %d, stdout empty: %s"
      % (proc.returncode, proc.stdout == ""))

print("\n%s" % ("ALL PASSED" if failures == 0 else "%d FAILURES" % failures))
sys.exit(1 if failures else 0)
