import io, os, runpy, sys
from collections import Counter

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(WS, "wordstats.py")

def run_tool(path):
    old_argv, old_out = sys.argv, sys.stdout
    sys.argv = ["wordstats.py", path]
    buf = io.StringIO(); sys.stdout = buf
    rc = 0
    try:
        runpy.run_path(TOOL, run_name="__main__")
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else 0
    finally:
        sys.stdout = old_out; sys.argv = old_argv
    return rc, buf.getvalue()

def oracle(text):
    """Independent oracle: manual char loop for words; explicit line rule."""
    words, cur = [], []
    for ch in text:
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            cur.append(ch.lower())
        else:
            if cur: words.append("".join(cur)); cur = []
    if cur: words.append("".join(cur))
    lines = text.count("\n") + (0 if (not text or text.endswith("\n")) else 1)
    if words:
        c = Counter(words)
        top = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    else:
        top = ("-", 0)
    return ("lines: %d\nwords: %d\ntop: %s %d\n" % (lines, len(words), top[0], top[1]))

def mk(name, data, binary=False):
    p = os.path.join(WS, "tests", name)
    with open(p, "wb" if binary else "w", newline="" if not binary else None) as fh:
        fh.write(data)
    return p

# text fixtures (str) - written without newline translation so bytes match exactly
cases = [
    ("sample.txt", "Hello, HELLO world! The quick brown fox jumps over the lazy dog.\n"
        "The dog barks 123 times; the fox runs_and_jumps too. Hello again!\n\nThat's all -- folks.\n"),
    ("empty.txt", ""),
    ("no_words.txt", "123 456 !!! ... ___\n??? --- \n"),
    ("tie.txt", "zebra apple mango zebra apple mango\n"),
    ("no_trail_nl.txt", "alpha beta beta\nalpha alpha\n"),
    ("crlf.txt", "Alpha beta gamma.\r\nAlpha alpha!\r\n"),
    ("blank_lines.txt", "a\n\n\nb a\n\n"),
    ("only_nl.txt", "\n"),
    ("unicode.txt", "café naïve ÅÄÖ müller coördinatie\nZebra zebra\n"),
    ("apostrophes.txt", "don't can't won't o'clock 'quoted' 3rd 4th _under_\n"),
    ("one_word.txt", "solo"),
    ("mixed.txt", "MiXeD CaSe MIXED case MIXED\ncase case\n99 bottles 99 bottles\n"),
    ("digits_split.txt", "abc123def 456 ghi_789_jkl\n"),
    ("crlf_only.txt", "a\r\nb\r\n\r\n"),
    ("tie_long.txt", "bb aa bb aa cc cc aa\n"),
    ("case_only_diff.txt", "AAA aaa AaA\n"),
    ("no_nl_at_all.txt", "alpha beta alpha"),
    ("nl_then_words.txt", "\nzz zz\n"),
]
# binary fixtures: tool reads as UTF-8 with replacement, so oracle uses the same bytes decoded UTF-8/replace
bin_cases = [
    ("bom.txt", b"\xef\xbb\xbfhello hello world\n"),
    ("mac.txt", b"one two\rthree four\r"),
    ("binary_bytes.txt", b"alpha beta\x00gamma\n\x01\x02 delta\n"),
]

fails = 0
for name, data in cases:
    p = mk(name, data)
    rc, out = run_tool(p)
    exp = oracle(data)
    ok = (rc == 0 and out == exp)
    if not ok: fails += 1
    print(("PASS" if ok else "FAIL"), f"{name:20s}", repr(out), "" if ok else f"| expected {exp!r}")

for name, data in bin_cases:
    p = mk(name, data, binary=True)
    rc, out = run_tool(p)
    text = data.decode("utf-8", "replace")  # same view the tool takes
    exp = oracle(text)
    ok = (rc == 0 and out == exp)
    if not ok: fails += 1
    print(("PASS" if ok else "FAIL"), f"{name:20s}", repr(out), "" if ok else f"| expected {exp!r}")

# big file
p = mk("big.txt", "".join(" ".join(["alpha","beta","gamma","delta"][(i+j)%4] for j in range(4)) + "\n" for i in range(50000)))
rc, out = run_tool(p)
ok = (rc == 0 and out == "lines: 50000\nwords: 200000\ntop: alpha 50000\n")
if not ok: fails += 1
print(("PASS" if ok else "FAIL"), "big.txt            ", repr(out), "rc:", rc)

# missing file: no traceback, empty stdout, nonzero rc
rc, out = run_tool(os.path.join(WS, "tests", "nope.txt"))
print("missing-file rc:", rc, "stdout empty:", out == "")

# no args: usage message, empty stdout, nonzero rc
old = sys.argv; sys.argv = ["wordstats.py"]
buf = io.StringIO(); oldout = sys.stdout; sys.stdout = buf
try: runpy.run_path(TOOL, run_name="__main__")
except SystemExit as e: rc = e.code
finally: sys.stdout = oldout; sys.argv = old
print("no-args rc:", rc, "stdout empty:", buf.getvalue() == "")

print("TOTAL FAILURES:", fails)
