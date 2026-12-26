import io, sys, runpy, os
from collections import Counter

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def expected(text):
    """Independent oracle: manual char loop for words, explicit line rule."""
    words = []
    cur = []
    for ch in text:
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            cur.append(ch.lower())
        else:
            if cur:
                words.append("".join(cur))
                cur = []
    if cur:
        words.append("".join(cur))
    # lines: split by '\n', trailing final newline adds no extra line
    lines = text.count("\n") + (0 if (not text or text.endswith("\n")) else 1)
    if words:
        c = Counter(words)
        top = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    else:
        top = ("-", 0)
    return "lines: %d\nwords: %d\ntop: %s %d\n" % (lines, len(words), top[0], top[1])

cases = {
    "tests/sample.txt": "Hello, HELLO world! The quick brown fox jumps over the lazy dog.\nThe dog barks 123 times; the fox runs_and_jumps too. Hello again!\n\nThat's all -- folks.\n",
    "tests/empty.txt": "",
    "tests/no_words.txt": "123 456 !!! ... ___\n??? --- \n",
    "tests/tie.txt": "zebra apple mango zebra apple mango\n",
    "tests/no_trailing_newline.txt": "alpha beta beta\nalpha alpha\n",
    "tests/crlf.txt": "Alpha beta gamma.\r\nAlpha alpha!\r\n",
    "tests/blank_lines.txt": "a\n\n\nb a\n\n",
    "tests/only_newline.txt": "\n",
    "tests/unicode.txt": "café naïve ÅÄÖ müller coördinatie\nZebra zebra\n",
    "tests/apostrophes.txt": "don't can't won't o'clock 'quoted' 3rd 4th _under_\n",
    "tests/one_word.txt": "solo",
    "tests/mixed.txt": "MiXeD CaSe MIXED case MIXED\ncase case\n99 bottles 99 bottles\n",
    "tests/trailing_ws.txt": "one two   three\t\n\n\t \n",
    "tests/digits_split.txt": "abc123def 456 ghi_789_jkl\n",
    "tests/crlf_only.txt": "a\r\nb\r\n\r\n",
    "tests/tie_long.txt": "bb aa bb aa cc cc aa\n",
    "tests/case_only_diff.txt": "AAA aaa AaA\n",
}

def run_tool(path):
    argv = sys.argv
    sys.argv = ["wordstats.py", path]
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    rc = 0
    try:
        runpy.run_path(os.path.join(WS, "wordstats.py"), run_name="__main__")
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else 0
    finally:
        sys.stdout = old
        sys.argv = argv
    return rc, buf.getvalue()

ok = True
for path, content in cases.items():
    with open(path, "w", newline="") as fh:
        fh.write(content)
    rc, out = run_tool(path)
    exp = expected(content)
    status = "PASS" if (out == exp and rc == 0) else "FAIL"
    if status == "FAIL":
        ok = False
    print(f"{status} {path:34s} got={out!r}")
    if status == "FAIL":
        print(f"  exp={exp!r} rc={rc}")

# missing file
rc, out = run_tool("tests/does_not_exist.txt")
print("missing-file rc:", rc, "| stdout empty:", out == "")

print("ALL PASS" if ok else "SOME FAILED")
