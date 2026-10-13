import subprocess
import sys

files = {
    "sample.txt": "Hello, world! hello WORLD.\nfoo_bar baz42 qux\nHello again; hello--world?\n",
    "empty.txt": "",
    "no_words.txt": "123 456 !!! ___\n\n",
    "no_trailing_newline.txt": "one two two\nthree",
    "tie.txt": "b a a b\n",
    "blank_last.txt": "x\n\n",
    "crlf.txt": "dog dog\r\ncat\r\n",
    "digits_and_underscore.txt": "abc123def 45_67 ghi--jkl\n",
}

expected = {
    "sample.txt": "lines: 3\nwords: 12\ntop: hello 4",
    "empty.txt": "lines: 0\nwords: 0\ntop: - 0",
    "no_words.txt": "lines: 2\nwords: 0\ntop: - 0",
    "no_trailing_newline.txt": "lines: 2\nwords: 4\ntop: two 2",
    "tie.txt": "lines: 1\nwords: 4\ntop: a 2",
    "blank_last.txt": "lines: 2\nwords: 1\ntop: x 1",
    "crlf.txt": "lines: 2\nwords: 3\ntop: dog 2",
    "digits_and_underscore.txt": "lines: 1\nwords: 4\ntop: abc 1",
}

fails = 0
for name in files:
    r = subprocess.run([sys.executable, "wordstats.py", name],
                       capture_output=True, text=True)
    out = r.stdout.rstrip("\n")
    exp = expected[name]
    status = "PASS" if out == exp and r.returncode == 0 and r.stderr == "" else "FAIL"
    if status == "FAIL":
        fails += 1
    print(f"[{status}] {name}\n  out: {out!r}\n  exp: {exp!r}")

# unicode sanity check: show the actual words split from non-ascii text
sys.path.insert(0, ".")
import wordstats
uni = "cafe\u0301 na\u00efve KELVIN:\u212a"
print("unicode words:", wordstats.find_words(uni))
print("unicode lines/words:", wordstats.count_lines(uni), len(wordstats.find_words(uni)))

r = subprocess.run([sys.executable, "wordstats.py", "nope.txt"], capture_output=True, text=True)
print("missing file -> rc", r.returncode, "stdout empty:", r.stdout == "", "stderr:", r.stderr.strip()[:40])
r = subprocess.run([sys.executable, "wordstats.py"], capture_output=True, text=True)
print("no args -> rc", r.returncode, "stdout empty:", r.stdout == "")

print("FAILURES:", fails)
