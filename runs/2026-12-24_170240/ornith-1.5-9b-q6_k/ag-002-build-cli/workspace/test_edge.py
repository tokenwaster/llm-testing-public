import os
import subprocess
import sys

def find_wordstats():
    # The harness rewrites __file__ to a Windows temp path. Find the real one
    # by scanning the current directory tree.
    root = os.getcwd()
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        if "wordstats.py" in filenames:
            found.append(os.path.join(dirpath, "wordstats.py"))
    return found

ws_wordstats = find_wordstats()
print("found:", ws_wordstats)
HERE = os.path.dirname(ws_wordstats[0])
WS = os.path.dirname(HERE)
print("HERE:", HERE, "WS:", WS)

def run(content_bytes):
    path = os.path.join(WS, "_t.txt")
    with open(path, "wb") as f:
        f.write(content_bytes)
    p = subprocess.run([sys.executable, HERE, path],
                       capture_output=True, text=True)
    os.remove(path)
    return p.returncode, p.stdout, p.stderr

def check(name, content_bytes, expected):
    rc, out, err = run(content_bytes)
    ok = rc == 0 and out == expected
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    if not ok:
        print("  expected:", repr(expected))
        print("  got out :", repr(out))
        if err:
            print("  stderr  :", err)

# 1. sample file already validated manually
check("sample", b"Hello, World!\nhello world\nthe quick brown fox\nthe quick brown fox jumps over the lazy dog\n42 numbers 3.14 and more numbers\n_word with underscores\nCamelCase and camel_case\nThe END.\n",
      "lines: 8\nwords: 30\ntop: the 4\n")

# 2. empty file -> 0 lines, 0 words, top - 0
check("empty", b"", "lines: 0\nwords: 0\ntop: - 0\n")

# 3. single line with trailing newline -> 1 line
check("one-line-nl", b"Hello World\n", "lines: 1\nwords: 2\ntop: hello 1\n")

# 4. single line no trailing newline -> 1 line
check("one-line-nonl", b"Hello World", "lines: 1\nwords: 2\ntop: hello 1\n")

# 5. two lines, second without trailing newline
check("two-lines-no-final-nl", b"aa\nbb", "lines: 2\nwords: 2\ntop: aa 1\n")

# 6. two lines both with trailing newline -> 2 lines
check("two-lines-final-nl", b"aa\nbb\n", "lines: 2\nwords: 2\ntop: aa 1\n")

# 7. tie broken alphabetically (early wins)
check("tie-alpha", b"banana\napple\ncherry\napple\nbanana\n",
      "lines: 5\nwords: 5\ntop: apple 2\n")

# 8. all punctuation / digits -> no words
check("no-words", b"123 !!! ... ___", "lines: 1\nwords: 0\ntop: - 0\n")

# 9. only whitespace
check("whitespace", b"   \n\t\n ", "lines: 2\nwords: 0\ntop: - 0\n")

# 10. mixed case lowercasing
check("case", b"ABC abc AbC", "lines: 1\nwords: 3\ntop: abc 3\n")

# 11. underscores separate words
check("underscores", b"foo_bar_baz", "lines: 1\nwords: 3\ntop: bar 1\n")

# 12. empty file with a single trailing newline -> 0 lines
check("single-nl", b"\n", "lines: 0\nwords: 0\ntop: - 0\n")

# 13. CRLF handling
check("crlf", b"alpha\r\nalpha\r\nbeta\r\n", "lines: 3\nwords: 3\ntop: alpha 2\n")
