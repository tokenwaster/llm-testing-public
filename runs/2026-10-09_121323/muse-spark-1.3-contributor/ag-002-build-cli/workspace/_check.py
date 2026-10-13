#!/usr/bin/env python3
import subprocess, os, sys

def run(content_bytes, label):
    p = "_test_tmp.txt"
    with open(p, "wb") as f:
        f.write(content_bytes)
    r = subprocess.run([sys.executable, "wordstats.py", p], capture_output=True, text=True)
    print(f"=== {label} ===")
    print(repr(content_bytes))
    print(r.stdout, end="")
    if r.stderr:
        print("STDERR:", r.stderr)
    print(f"(exit {r.returncode}, lines_out={len(r.stdout.splitlines())})")
    print()
    os.remove(p)

run(b"", "empty file -> expect lines:0 words:0 top:- 0")
run(b"123 456 !!!\n___\n", "no words")
run(b"b a b a\n", "tie a/b -> a wins")
run(b"one two", "no trailing newline, 1 line")
run(b"one two\n", "with trailing newline, still 1 line")
run(b"a\nb\nc", "3 lines no trailing newline")
run(b"a\nb\nc\n", "3 lines with trailing newline")
run(b"a\n\nb\n", "blank middle line")
run(b"hello_world 123abc XYZ", "separators")
