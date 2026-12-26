"""Real end-to-end CLI check: run `python wordstats.py <file>` through the
shell exactly as the task specifies, then verify the raw bytes on stdout."""
import os, subprocess, sys, tempfile

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tool = os.path.join(WS, "wordstats.py")

content = ("The quick brown fox. The fox jumps!\n"
           "the DOG barks; the dog RUNS.\n\n"
           "the end.\n")
d = tempfile.mkdtemp()
p = os.path.join(d, "cli_sample.txt")
with open(p, "w", newline="") as fh:
    fh.write(content)

# exact invocation from the task statement
proc = subprocess.run([sys.executable, "wordstats.py", p],
                      capture_output=True, cwd=WS)
print("returncode:", proc.returncode)
print("stdout repr:", proc.stdout)
print("stderr repr:", proc.stderr)
print("exact match:", proc.stdout == b"lines: 4\nwords: 14\ntop: the 6\n")

# relative-path invocation from the workspace dir
proc2 = subprocess.run([sys.executable, "wordstats.py", os.path.relpath(p, WS)],
                       capture_output=True, cwd=WS)
print("relative path works:", proc2.returncode == 0 and proc2.stdout == proc.stdout)
