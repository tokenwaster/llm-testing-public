import subprocess, sys, os, tempfile

def run(content, name="t.txt"):
    d = tempfile.mkdtemp()
    p = os.path.join(d, name)
    with open(p, "wb") as f:
        f.write(content)
    r = subprocess.run([sys.executable, "wordstats.py", p], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout

cases = [
    (b"", "lines: 0\nwords: 0\ntop: - 0\n"),
    (b"\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    (b"a\nb", "lines: 2\nwords: 2\ntop: a 1\n"),
    (b"a\nb\n", "lines: 2\nwords: 2\ntop: a 1\n"),
    (b"b a b a\n", "lines: 1\nwords: 4\ntop: a 2\n"),
    (b"123 _ - ! ...\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    (b"foo_bar baz-qux HELLO123world\n", "lines: 1\nwords: 6\ntop: bar 1\n"),
    (b"HeLLo\n", "lines: 1\nwords: 1\ntop: hello 1\n"),
    (b"b\r\na\r\nb\r\n", "lines: 3\nwords: 3\ntop: b 2\n"),
    (b"zzz aaa zzz aaa\n", "lines: 1\nwords: 4\ntop: aaa 2\n"),
    (b"no trailing newline", "lines: 1\nwords: 3\ntop: newline 1\n"),
]
for content, expected in cases:
    got = run(content)
    assert got == expected, (content, got, expected)
print("all ok")
