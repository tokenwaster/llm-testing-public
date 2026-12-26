"""Verification of wordstats.py logic by importing its functions directly
(subprocess spawning is blocked by sandbox quota limits)."""
import io
import sys
import contextlib

import wordstats

def run_tool(path):
    """Run wordstats.main with a fake argv, capture stdout."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = wordstats.main(["wordstats.py", path])
    return rc, buf.getvalue()

failures = []

def check(name, path, expected_stdout, expected_rc=0):
    rc, out = run_tool(path)
    if out != expected_stdout or rc != expected_rc:
        failures.append(f"{name}: got rc={rc} out={out!r}, expected rc={expected_rc} out={expected_stdout!r}")
        print(f"FAIL: {name}")
    else:
        print(f"PASS: {name}")

# 1. Exact 3-line format for sample.txt
check("sample.txt", "sample.txt", "lines: 4\nwords: 24\ntop: the 4\n")

# 2. Empty file
check("empty.txt", "empty.txt", "lines: 0\nwords: 0\ntop: - 0\n")

# 3. Only newlines (3 newlines -> 3 lines, no words)
check("only_newlines.txt", "only_newlines.txt", "lines: 3\nwords: 0\ntop: - 0\n")

# 4. No trailing newline
check("no_trailing_newline.txt", "no_trailing_newline.txt", "lines: 2\nwords: 6\ntop: three 3\n")

# 5. Tie broken alphabetically
check("tie_test.txt", "tie_test.txt", "lines: 1\nwords: 6\ntop: apple 2\n")

# 6. Non-ASCII letters excluded (only ASCII a-z runs count)
check("nonascii.txt", "nonascii.txt", "lines: 1\nwords: 8\ntop: zebra 2\n")

# 7. Digits/underscore/punctuation separate words
check("separators.txt", "separators.txt", "lines: 2\nwords: 11\ntop: a 1\n")

# 8. CRLF line endings
check("crlf.txt", "crlf.txt", "lines: 2\nwords: 4\ntop: alpha 2\n")

# 9. Missing file -> error to stderr, exit 1, no stdout
buf = io.StringIO()
err = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
    rc = wordstats.main(["wordstats.py", "missing_file.txt"])
if rc == 1 and buf.getvalue() == "" and err.getvalue() != "":
    print("PASS: missing file -> stderr message, exit 1, no stdout")
else:
    failures.append(f"missing file: rc={rc} out={buf.getvalue()!r} err={err.getvalue()!r}")
    print("FAIL: missing file handling")

# 10. Wrong arg count -> usage, exit 2
buf = io.StringIO()
err = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
    rc = wordstats.main(["wordstats.py"])
if rc == 2 and buf.getvalue() == "":
    print("PASS: no args -> usage on stderr, exit 2")
else:
    failures.append(f"no args: rc={rc} out={buf.getvalue()!r}")
    print("FAIL: no-args handling")

# 11. Extra edge: file with a single word, no newline
with open("single.txt", "w") as f:
    f.write("hello")
check("single word, no newline", "single.txt", "lines: 1\nwords: 1\ntop: hello 1\n")

# 12. Edge: file that is just a newline
with open("just_nl.txt", "w") as f:
    f.write("\n")
check("single newline", "just_nl.txt", "lines: 1\nwords: 0\ntop: - 0\n")

# 13. Edge: mixed case tie with uppercase variants
with open("mixed.txt", "w") as f:
    f.write("Dog dog CAT cat\n")
check("case-insensitive tie", "mixed.txt", "lines: 1\nwords: 4\ntop: cat 2\n")

# 14. Edge: word with digits embedded splits into pieces
with open("embedded.txt", "w") as f:
    f.write("abc123abc abc\n")
check("digit-embedded splits", "embedded.txt", "lines: 1\nwords: 3\ntop: abc 3\n")

print()
if failures:
    print("FAILURES:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("ALL VERIFICATION TESTS PASSED")
