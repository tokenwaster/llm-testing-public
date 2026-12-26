import subprocess, sys, os

def run(path):
    r = subprocess.run([sys.executable, "wordstats.py", path], capture_output=True, text=True)
    return r.stdout, r.stderr, r.returncode

def check(name, content_bytes, expected):
    p = f"_test_{name}.txt"
    with open(p, "wb") as f:
        f.write(content_bytes)
    out, err, code = run(p)
    status = "OK" if out == expected and code == 0 else "FAIL"
    print(f"[{status}] {name}: got {out!r} expected {expected!r} (rc={code} err={err!r})")
    os.remove(p)

check("empty", b"", "lines: 0\nwords: 0\ntop: - 0\n")
check("only-punct", b"123 _?!\n!!!\n", "lines: 2\nwords: 0\ntop: - 0\n")
check("no-trailing", b"a b", "lines: 1\nwords: 2\ntop: a 1\n")
check("trailing", b"a b\n", "lines: 1\nwords: 2\ntop: a 1\n")
check("tie", b"b a b a", "lines: 1\nwords: 4\ntop: a 2\n")
check("underscore-digit", b"foo_bar2 baz", "lines: 1\nwords: 3\ntop: bar 1\n")
check("case", b"Hello HELLO hello", "lines: 1\nwords: 3\ntop: hello 3\n")
check("blank-line", b"a\n\nb\n", "lines: 3\nwords: 2\ntop: a 1\n")
check("single-newline", b"\n", "lines: 1\nwords: 0\ntop: - 0\n")
check("multi", b"Hello, World! Hello\nfoo_bar2 baz\nHELLO?\n", "lines: 3\nwords: 7\ntop: hello 3\n")
# exact three lines check
out, _, _ = run("sample.txt")
assert out.count("\n") == 3 and out.endswith("\n"), f"not exactly 3 lines: {out!r}"
print("exactly-three-lines OK")
