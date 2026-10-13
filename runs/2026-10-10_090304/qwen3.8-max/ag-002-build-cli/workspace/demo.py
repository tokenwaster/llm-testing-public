#!/usr/bin/env python3
"""Demo: run wordstats.py against the sample files and show raw output."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for name in ("sample1.txt", "nowords.txt"):
    path = os.path.join(HERE, "samples", name)
    print("--- {} ---".format(name))
    print(open(path, encoding="utf-8").read(), end="")
    print("--- output ---")
    proc = subprocess.run([sys.executable, os.path.join(HERE, "wordstats.py"), path],
                          capture_output=True, text=True)
    print(proc.stdout, end="")
    print("(exit {})".format(proc.returncode))
    print()
