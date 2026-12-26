import subprocess
import sys
import os

def run(content, name):
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)
    r = subprocess.run([sys.executable, "wordstats.py", name],
                       capture_output=True, text=True)
    os.remove(name)
    return r.stdout, r.stderr, r.returncode

cases = [
    # hello x2, world x2, foo, bar, baz x2, second, line, here = 11; tie -> baz
    ("Hello, world! hello WORLD2 foo_bar baz-baz\nsecond line here\n",
     "lines: 2\nwords: 11\ntop: baz 2\n"),
    ("", "lines: 0\nwords: 0\ntop: - 0\n"),
    ("1234 !@#$ ___\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("one", "lines: 1\nwords: 1\ntop: one 1\n"),
    ("one\n", "lines: 1\nwords: 1\ntop: one 1\n"),
    ("\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    ("b b a a c\n", "lines: 1\nwords: 5\ntop: a 2\n"),  # tie -> alphabetically earliest
    ("a\n\nb\n", "lines: 3\nwords: 2\ntop: a 1\n"),
    # don t stop can t x y z z = 9 words; t and z tie at 2 -> t wins alphabetically
    ("don't stop2can't x_y z9z\n", "lines: 1\nwords: 9\ntop: t 2\n"),
]

ok = True
for i, (content, expected) in enumerate(cases):
    out, err, rc = run(content, f"sample_{i}.txt")
    status = "PASS" if out == expected and rc == 0 else "FAIL"
    if status == "FAIL":
        ok = False
        print(f"case {i}: {status}\nexpected: {expected!r}\ngot: {out!r} stderr={err!r} rc={rc}")
    else:
        print(f"case {i}: {status}")

# Demo output for a sample file
out, _, _ = run("The quick brown fox. The FOX! fox42\njumps_over the lazy-dog dog\n", "sample.txt")
print("--- sample demo ---")
print(out, end="")
sys.exit(0 if ok else 1)
