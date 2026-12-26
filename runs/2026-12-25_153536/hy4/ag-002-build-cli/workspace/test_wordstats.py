"""Local checks for wordstats.py (in-process to avoid subprocess limits)."""

import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE / "_wordstats_case_input.txt"
sys.path.insert(0, str(HERE))
import wordstats  # noqa: E402


def run(path: Path) -> str:
    output = io.StringIO()
    with redirect_stdout(output):
        code = wordstats.main(["wordstats.py", str(path)])
    assert code == 0, code
    return output.getvalue().replace("\r\n", "\n")


def check(name: str, data: bytes, expected: str) -> None:
    INPUT.write_bytes(data)
    try:
        actual = run(INPUT)
    finally:
        INPUT.unlink(missing_ok=True)
    assert actual == expected, f"{name}: expected {expected!r}, got {actual!r}"
    print(f"PASS {name}")


def main() -> None:
    check(
        "sample.txt",
        (HERE / "sample.txt").read_bytes(),
        "lines: 3\nwords: 11\ntop: apple 2\n",
    )
    check(
        "empty file",
        b"",
        "lines: 0\nwords: 0\ntop: - 0\n",
    )
    check(
        "one empty line",
        b"\n",
        "lines: 1\nwords: 0\ntop: - 0\n",
    )
    check(
        "blank lines and trailing newlines",
        b"one\n\nthree\n\n",
        "lines: 4\nwords: 2\ntop: one 1\n",
    )
    check(
        "no words",
        b"123 --- ___\n...\n",
        "lines: 2\nwords: 0\ntop: - 0\n",
    )
    check(
        "case and tie breaking",
        b"b a B\nBeta alpha\n",
        "lines: 2\nwords: 5\ntop: b 2\n",
    )
    check(
        "alphabetical tie and no trailing newline",
        b"zoo\napple",
        "lines: 2\nwords: 2\ntop: apple 1\n",
    )
    check(
        "separators and CRLF",
        b"ONE_1two! three\r\nFour-four\n",
        "lines: 2\nwords: 5\ntop: four 2\n",
    )
    check(
        "non-ASCII letters are separators",
        "café ÉCLAIR\n".encode("utf-8"),
        "lines: 1\nwords: 2\ntop: caf 1\n",
    )


if __name__ == "__main__":
    main()
