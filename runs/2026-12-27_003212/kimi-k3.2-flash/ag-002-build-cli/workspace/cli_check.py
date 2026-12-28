"""Helper script used to verify wordstats.py against sample.txt."""

import contextlib
import io
import sys

import wordstats

sys.argv = ["wordstats.py", "sample.txt"]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    wordstats.main()
print(buf.getvalue(), end="")
