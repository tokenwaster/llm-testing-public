import subprocess
import sys
import tempfile
from pathlib import Path

script = Path(__file__).with_name("wordstats.py")

cases = [
    (b"", "lines: 0\nwords: 0\ntop: - 0\n"),
    (b"123 ___\n!!!", "lines: 2\nwords: 0\ntop: - 0\n"),
    (b"Apple apple BANANA banana\n", "lines: 1\nwords: 4\ntop: apple 2\n"),
    (b"one_two 3three FOUR\nfive", "lines: 2\nwords: 5\ntop: five 1\n"),
    (b"\n", "lines: 1\nwords: 0\ntop: - 0\n"),
    (b"a\n\n", "lines: 2\nwords: 1\ntop: a 1\n"),
]

with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "input.txt"
    for content, expected in cases:
        path.write_bytes(content)
        result = subprocess.run(
            [sys.executable, str(script), str(path)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert result.stdout == expected, (content, result.stdout, expected)
        assert result.stderr == "", (content, result.stderr)

print(f"All {len(cases)} tests passed.")
