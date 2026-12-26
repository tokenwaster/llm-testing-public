import re
from collections import Counter

def stats(text):
    if text == "":
        n_lines = 0
    elif text.endswith("\n"):
        n_lines = text.count("\n")
    else:
        n_lines = text.count("\n") + 1
    words = re.findall(r"[a-z]+", text.lower())
    n_words = len(words)
    if n_words == 0:
        return f"lines: {n_lines}\nwords: 0\ntop: - 0\n"
    counts = Counter(words)
    mc = max(counts.values())
    tw = min(w for w, c in counts.items() if c == mc)
    return f"lines: {n_lines}\nwords: {n_words}\ntop: {tw} {mc}\n"

cases = [
    ("empty", "", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("only-punct", "123 _?!\n!!!\n", "lines: 2\nwords: 0\ntop: - 0\n"),
    ("no-trailing", "a b", "lines: 1\nwords: 2\ntop: a 1\n"),
    ("trailing", "a b\n", "lines: 1\nwords: 2\ntop: a 1\n"),
    ("tie", "b a b a", "lines: 1\nwords: 4\ntop: a 2\n"),
    ("underscore-digit", "foo_bar2 baz", "lines: 1\nwords: 3\ntop: bar 1\n"),
    ("case", "Hello HELLO hello", "lines: 1\nwords: 3\ntop: hello 3\n"),
    ("blank-line", "a\n\nb\n", "lines: 3\nwords: 2\ntop: a 1\n"),
    ("single-newline", "\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("multi", "Hello, World! Hello\nfoo_bar2 baz\nHELLO?\n", "lines: 3\nwords: 7\ntop: hello 3\n"),
]
ok = True
for name, text, exp in cases:
    got = stats(text)
    s = "OK" if got == exp else "FAIL"
    if got != exp:
        ok = False
    print(f"[{s}] {name}: got {got!r} expected {exp!r}")
print("ALL OK" if ok else "SOME FAILED")
