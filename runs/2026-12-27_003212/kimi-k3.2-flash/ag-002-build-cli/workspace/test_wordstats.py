import contextlib
import io
import os
import sys

import wordstats


def run_ws(content):
    path = "_sample_test_input.txt"
    with open(path, "wb") as f:
        f.write(content.encode("utf-8"))
    old_argv = sys.argv
    sys.argv = ["wordstats.py", path]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            wordstats.main()
    finally:
        sys.argv = old_argv
        if os.path.exists(path):
            os.remove(path)
    return buf.getvalue()


def test_basic_sample():
    out = run_ws("Hello, World! hello_world 123 apple\nBanana APPLE.\n")
    assert out == "lines: 2\nwords: 7\ntop: apple 2\n"


def test_alphabetical_tie():
    out = run_ws("banana apple banana apple")
    assert out == "lines: 1\nwords: 4\ntop: apple 2\n"


def test_no_words():
    out = run_ws("123 !! __\n---")
    assert out == "lines: 2\nwords: 0\ntop: - 0\n"


def test_empty_file():
    out = run_ws("")
    assert out == "lines: 0\nwords: 0\ntop: - 0\n"


def test_non_ascii_separators():
    out = run_ws("café naïve Привет abc")
    assert out == "lines: 1\nwords: 4\ntop: abc 1\n"


def test_crlf_and_trailing_newlines():
    out = run_ws("a\r\nb\r\n\r\n")
    assert out == "lines: 3\nwords: 2\ntop: a 1\n"
