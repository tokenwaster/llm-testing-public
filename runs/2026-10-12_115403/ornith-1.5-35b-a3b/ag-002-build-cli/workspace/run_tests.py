import subprocess, sys

def run(path):
    r = subprocess.run([sys.executable, "wordstats.py", path],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.returncode
    return r.stdout.splitlines()

# Tie: 'apple' and 'banana' both appear twice -> alphabetical tie-break -> apple
with open("tie.txt", "w") as f:
    f.write("apple banana\napple banana\n")
assert run("tie.txt") == ["lines: 2", "words: 4", "top: apple 2"]

# No trailing newline, single line, one word repeated -> 1 line
with open("notrail.txt", "w") as f:
    f.write("foo bar foo")
assert run("notrail.txt") == ["lines: 1", "words: 3", "top: foo 2"]

# Empty file -> 0 lines, 0 words, top: - 0
assert run("empty.txt") == ["lines: 0", "words: 0", "top: - 0"]

# No words (only digits/punct/underscore) -> top: - 0
out = run("nowords.txt")
assert out[1] == "words: 0"
assert out[2] == "top: - 0"

# Single word file with no newline
with open("single.txt", "w") as f:
    f.write("hello")
assert run("single.txt") == ["lines: 1", "words: 1", "top: hello 1"]

# Trailing newlines only -> still counts the single content line, not extras
with open("trailing.txt", "w") as f:
    f.write("hello\n\n\n")   # one word + trailing blank lines
assert run("trailing.txt") == ["lines: 3", "words: 1", "top: hello 1"]

# Case-insensitivity and mixed separators (digits, underscore, punctuation)
with open("mix.txt", "w") as f:
    f.write("Word\nWORD word_thing WORD!")   # 'word' x4, 'thing' x1
assert run("mix.txt") == ["lines: 3", "words: 5", "top: word 4"]

print("ALL ASSERTIONS PASSED")
