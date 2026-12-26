import os
import subprocess
import sys
import tempfile

CASES = [
    # (content, expected stdout)
    ("Hello world!\nHello, WORLD. foo_bar 123abc\n",
     "lines: 2\nwords: 7\ntop: hello 2\n"),
    ("", "lines: 0\nwords: 0\ntop: - 0\n"),
    # 4 words, all count 1 -> alphabetically earliest is "at"
    ("no newline at end", "lines: 1\nwords: 4\ntop: at 1\n"),
    ("a\n", "lines: 1\nwords: 1\ntop: a 1\n"),
    ("a\n\n", "lines: 2\nwords: 1\ntop: a 1\n"),
    ("\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("123 ___ !!!", "lines: 1\nwords: 0\ntop: - 0\n"),
    # tie broken alphabetically: beta and alpha both appear twice
    ("beta alpha beta alpha gamma\n", "lines: 1\nwords: 5\ntop: alpha 2\n"),
    # uppercase lowercased; underscores/digits/punct separate words
    ("ABC_def123GHI-jkl\n", "lines: 1\nwords: 4\ntop: abc 1\n"),
    # non-ASCII letters are not word chars: caf, na, ve
    ("caf\u00e9 na\u00efve\n", "lines: 1\nwords: 3\ntop: caf 1\n"),
    # multiple trailing newlines: x, '', '' -> 3 lines
    ("x\n\n\n", "lines: 3\nwords: 1\ntop: x 1\n"),
    # CRLF: \r is punctuation, so it separates words; lines split on \n
    ("one\r\ntwo\r\n", "lines: 2\nwords: 2\ntop: one 1\n"),
]

failures = 0
for i, (content, expected) in enumerate(CASES):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8", newline="") as f:
        f.write(content)
        path = f.name
    try:
        proc = subprocess.run([sys.executable, "wordstats.py", path],
                              capture_output=True, text=True)
        out = proc.stdout
        if proc.returncode != 0 or out != expected:
            failures += 1
            print("FAIL case %d" % i)
            print("  input:    %r" % content)
            print("  expected: %r" % expected)
            print("  got:      %r (rc=%d, stderr=%r)"
                  % (out, proc.returncode, proc.stderr))
        else:
            print("PASS case %d" % i)
    finally:
        os.unlink(path)

# usage error: no args -> nonzero exit, nothing on stdout
proc = subprocess.run([sys.executable, "wordstats.py"],
                      capture_output=True, text=True)
assert proc.returncode != 0 and proc.stdout == "", "usage error handling"
print("PASS usage-error case")

sys.exit(1 if failures else 0)
