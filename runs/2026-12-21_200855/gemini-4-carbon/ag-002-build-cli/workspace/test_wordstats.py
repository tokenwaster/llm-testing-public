import subprocess
import sys
import tempfile
import os

from wordstats import compute_stats

# Empty file
assert compute_stats("") == (0, 0, "-", 0)
# Single newline
assert compute_stats("\n") == (1, 0, "-", 0)
# No words, multiple lines, no trailing newline
assert compute_stats("123\n456_789") == (2, 0, "-", 0)
# Tie breaking and word splitting
assert compute_stats("Zoo_apple! APPLE123zoo\n") == (1, 4, "apple", 2)
# Multi-line with and without trailing newline
assert compute_stats("a\nb\nc") == (3, 3, "a", 1)
assert compute_stats("a\nb\nc\n") == (3, 3, "a", 1)
assert compute_stats("a\n\n") == (2, 1, "a", 1)

print("All unit assertions passed!")
