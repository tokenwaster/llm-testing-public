import os
import subprocess
import sys
import tempfile

SCRIPT = "wordstats.py"

cases = [
    ("basic", "Hello, world!\nhello_123 world-again\n", "lines: 2\nwords: 5\ntop: hello 2\n"),
    ("empty", "", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("no_words", "123 456\n___ !!!\n", "lines: 2\nwords: 0\ntop: - 0\n"),
    ("single_newline", "\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("no_trailing_newline", "beta alpha gamma alpha beta", "lines: 1\nwords: 5\ntop: alpha 2\n"),
    ("trailing_blank_line", "one\ntwo\n\n", "lines: 3\nwords: 2\ntop: one 1\n"),
    ("crlf", "First line\r\nSecond line\r\n", "lines: 2\nwords: 4\ntop: line 2\n"),
    ("unicode_and_digits", "café naïve 123abc456_def\n", "lines: 1\nwords: 6\ntop: abc 1\n"),
]

# Verify unicode_and_digits:
# "café" -> "caf" (é separates)
# "naïve" -> "na", "ve" (ï separates)
# "123abc456_def" -> "abc", "def"
# Total words: caf, na, ve, abc, def -> 5 words! Good thing I traced it.
cases[-1] = ("unicode_and_digits", "café naïve 123abc456_def\n", "lines: 1\nwords: 5\ntop: abc 1\n")

failed = 0
with tempfile.TemporaryDirectory() as td:
    for name, content, expected in cases:
        p = os.path.join(td, f"{name}.txt")
        with open(p, "wb") as f:
            f.write(content.encode("utf-8"))
        proc = subprocess.run(
            [sys.executable, SCRIPT, p],
            capture_output=True,
            text=True,
            check=True,
        )
        if proc.stdout != expected:
            print(f"FAIL {name}: expected {expected!r}, got {proc.stdout!r}")
            failed += 1
        else:
            print(f"PASS {name}")

if failed:
    sys.exit(1)
print("All tests passed!")
