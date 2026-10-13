import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "wordstats.py")


def run(content):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as fh:
        fh.write(content)
        path = fh.name
    try:
        out = subprocess.run([sys.executable, SCRIPT, path],
                             capture_output=True, text=True, check=True)
        return out.stdout
    finally:
        os.unlink(path)


def check(content, expected_lines, expected_words, expected_top):
    expected = ("lines: %d\nwords: %d\ntop: %s %d\n"
                % (expected_lines, expected_words, expected_top[0], expected_top[1]))
    got = run(content)
    assert got == expected, "input=%r\n got=%r\nwant=%r" % (content, got, expected)
    print("ok:", repr(content))


# 1. Normal text with punctuation, digits, underscores, mixed case.
check("Hello, hello world!\nThis is a test_file with digits 123...\nHello: WORLD.\n",
      3, 12, ("hello", 3))

# 2. Empty file.
check("", 0, 0, ("-", 0))

# 3. No words at all (only digits/punctuation).
check("123 456\n!!! ???\n", 2, 0, ("-", 0))

# 4. Trailing final newline does not add a line.
check("alpha beta\nalpha\n", 2, 3, ("alpha", 2))

# 5. No trailing newline.
check("alpha beta\nalpha", 2, 3, ("alpha", 2))

# 6. Ties broken alphabetically (not by first occurrence).
check("zebra apple apple zebra\n", 1, 4, ("apple", 2))

# 7. Three-way tie -> alphabetically first.
check("cat dog ant\n", 1, 3, ("ant", 1))

# 8. Single line, no newline at all.
check("only one line here", 1, 4, ("here", 1))

# 9. File with only a newline.
check("\n", 1, 0, ("-", 0))

# 10. Underscores/digits split words; non-ASCII letters are not word chars.
check("foo_bar baz9qux café foo\n", 1, 6, ("foo", 2))

# 11. Longer realistic text.
check("the quick brown fox jumps over the lazy dog; the dog barked.\nTHE END\n",
      2, 14, ("the", 4))

# 12. Blank lines in the middle still count as lines.
check("a\n\n\nb\n", 4, 2, ("a", 1))

# 13. Apostrophes split words.
check("don't stop\n", 1, 3, ("don", 1))

# 14. Word with embedded digits splits into two words.
check("abc1def abc\n", 1, 3, ("abc", 2))

# 15. Uppercase input is lowercased for counting.
check("AA aa Aa aA\n", 1, 4, ("aa", 4))

print("\nAll tests passed.")
