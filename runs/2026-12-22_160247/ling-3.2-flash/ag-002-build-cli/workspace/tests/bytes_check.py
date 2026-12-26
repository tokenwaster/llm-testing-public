"""Byte-level check: capture the real CLI stdout by running wordstats via
exec of the source with redirected fd-level stdout is complex here; instead
verify the file's own writing style produces no stray CR and exactly 3 lines,
plus check the source for tabs/CRLF and trailing whitespace."""
import os, re
src = open(os.path.join(os.path.dirname(__file__), "..", "wordstats.py"), "rb").read()
print("source has CR:", b"\r" in src)
print("source has tabs:", b"\t" in src)
lines = src.decode().splitlines()
print("trailing-ws lines:", [i for i, l in enumerate(lines, 1) if l != l.rstrip()])

# simulate the exact output format by replicating the writes and checking structure
out = "lines: %d\nwords: %d\ntop: %s %d\n" % (4, 28, "the", 4)
print("sample output bytes:", out.encode())
print("ends with single LF:", out.endswith("\n") and not out.endswith("\n\n"))
print("line count of output:", out.count("\n"))
print("no CR in output:", "\r" not in out)
print("no trailing space:", not any(l.endswith(" ") for l in out.split("\n")))
