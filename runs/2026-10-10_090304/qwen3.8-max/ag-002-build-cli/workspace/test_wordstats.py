#!/usr/bin/env python3
"""Self-tests for wordstats.py: unit tests plus end-to-end CLI runs."""

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "wordstats.py")

sys.path.insert(0, HERE)
import wordstats  # noqa: E402

failures = []


def check(name, got, want):
    if got == want:
        print("  ok   {}".format(name))
    else:
        print("  FAIL {}: got {!r}, want {!r}".format(name, got, want))
        failures.append(name)


def run_cli(data):
    """Write *data* (str or bytes) to a temp file; return the tool's stdout."""
    raw = data.encode("utf-8") if isinstance(data, str) else data
    fd, path = tempfile.mkstemp(suffix=".txt")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(raw)
        proc = subprocess.run([sys.executable, TOOL, path],
                              capture_output=True, text=True)
        assert proc.returncode == 0, (proc.returncode, proc.stderr)
        return proc.stdout
    finally:
        os.unlink(path)


def read_sample(name):
    with open(os.path.join(HERE, "samples", name), encoding="utf-8") as fh:
        return fh.read()


print("== unit: count_lines ==")
check("empty", wordstats.count_lines(""), 0)
check("no newline", wordstats.count_lines("hello"), 1)
check("trailing newline", wordstats.count_lines("hello\n"), 1)
check("two lines", wordstats.count_lines("a\nb\n"), 2)
check("blank middle", wordstats.count_lines("a\n\nb\n"), 3)
check("only newline", wordstats.count_lines("\n"), 1)
check("two newlines", wordstats.count_lines("\n\n"), 2)
check("crlf", wordstats.count_lines("a\r\nb\r\n"), 2)

print("== unit: find_words ==")
check("simple", wordstats.find_words("Hello, World!"), ["hello", "world"])
check("underscores split", wordstats.find_words("foo_bar"), ["foo", "bar"])
check("digits split", wordstats.find_words("a1b22c"), ["a", "b", "c"])
check("no words", wordstats.find_words("123 !!! ___"), [])
check("apostrophe splits", wordstats.find_words("don't"), ["don", "t"])
check("non-ascii ignored", wordstats.find_words("caf\u00e9 na\u00efve"),
      ["caf", "na", "ve"])

print("== unit: top_word ==")
check("empty", wordstats.top_word([]), ("-", 0))
check("single", wordstats.top_word(["a"]), ("a", 1))
check("clear winner", wordstats.top_word("b a b".split()), ("b", 2))
check("tie -> alphabetical", wordstats.top_word("z a z a".split()), ("a", 2))
check("tie 3-way", wordstats.top_word("c b a c b a".split()), ("a", 2))
check("tie alphabetical, not first-seen",
      wordstats.top_word("m b m b".split()), ("b", 2))

print("== unit: compute_stats ==")
check("mixed", wordstats.compute_stats("The the THE dog\n"), (1, 4, "the", 3))

print("== cli: sample files ==")
check("sample1.txt", run_cli(read_sample("sample1.txt")),
      "lines: 3\nwords: 23\ntop: the 7\n")
check("nowords.txt", run_cli(read_sample("nowords.txt")),
      "lines: 3\nwords: 0\ntop: - 0\n")

print("== cli: edge cases ==")
check("empty file", run_cli(""), "lines: 0\nwords: 0\ntop: - 0\n")
check("no trailing newline", run_cli("one two two"),
      "lines: 1\nwords: 3\ntop: two 2\n")
check("blank lines only", run_cli("\n\n\n"),
      "lines: 3\nwords: 0\ntop: - 0\n")
check("punctuation only", run_cli("... --- !!!\n"),
      "lines: 1\nwords: 0\ntop: - 0\n")
check("crlf file", run_cli("alpha beta\r\nbeta gamma\r\n"),
      "lines: 2\nwords: 4\ntop: beta 2\n")
check("tie broken alphabetically", run_cli("zoo ant zoo ant\n"),
      "lines: 1\nwords: 4\ntop: ant 2\n")
check("uppercase folded", run_cli("Cat CAT cAt dog\n"),
      "lines: 1\nwords: 4\ntop: cat 3\n")
# "a_b a1b a_b" -> a,b,a,b,a,b  (6 words; a=3, b=3 -> tie -> "a")
check("underscore/digit separators", run_cli("a_b a1b a_b\n"),
      "lines: 1\nwords: 6\ntop: a 3\n")
# invalid utf-8 bytes must not crash; accented chars are not [a-z]
check("invalid utf-8 tolerated", run_cli(b"caf\xc3\xa9 caf\xc3\xa9 \xff\xfe\n"),
      "lines: 1\nwords: 2\ntop: caf 2\n")
check("tabs as separators", run_cli("red\tgreen\tred\n"),
      "lines: 1\nwords: 3\ntop: red 2\n")

print("== cli: output shape ==")
out = run_cli("hello world hello\n")
check("exactly three lines", len(out.rstrip("\n").split("\n")), 3)
check("exact bytes", out, "lines: 1\nwords: 3\ntop: hello 2\n")

print("== cli: usage / errors ==")
proc = subprocess.run([sys.executable, TOOL], capture_output=True, text=True)
check("no args -> exit 2", proc.returncode, 2)
check("no args -> empty stdout", proc.stdout, "")
check("no args -> usage on stderr", proc.stderr.strip() != "", True)
proc = subprocess.run([sys.executable, TOOL, os.path.join(HERE, "no-such-file.txt")],
                      capture_output=True, text=True)
check("missing file -> exit 1", proc.returncode, 1)
check("missing file -> empty stdout", proc.stdout, "")
proc = subprocess.run([sys.executable, TOOL, "a", "b"], capture_output=True, text=True)
check("too many args -> exit 2", proc.returncode, 2)

print()
if failures:
    print("{} FAILURE(S): {}".format(len(failures), failures))
    sys.exit(1)
print("All tests passed.")
