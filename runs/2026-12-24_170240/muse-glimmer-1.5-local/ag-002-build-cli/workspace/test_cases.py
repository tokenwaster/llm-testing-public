import subprocess, sys, os

def run(content, name):
    with open(name, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    r = subprocess.run([sys.executable, "wordstats.py", name], capture_output=True, text=True)
    print(f"--- {name!r} content={content!r} rc={r.returncode}")
    print(r.stdout, end="")
    if r.stderr: print("STDERR:", r.stderr, end="")
    print()

# sample: lines=2, words: hello,world,hello,again,world,hello,world,test = 8
# counts: hello 3, world 3, again 1, test 1 -> tie hello/world -> hello wins
run("Hello, World! Hello again.\nworld123 hello-world_test\n", "sample.txt")
# no trailing newline
run("Hello world", "t1.txt")  # lines 1, words 2, tie -> hello 1
# empty file
run("", "t2.txt")  # lines 0, words 0, top - 0
# only newline
run("\n", "t3.txt")  # lines 1, words 0
# no words, multiple lines, trailing newline
run("123 !!! ___ \n---\n", "t4.txt")  # lines 2, words 0
# no trailing newline, multiple lines
run("a b\na", "t5.txt")  # lines 2, words 3, top a 2
# digits/underscore separators, uppercase
run("ABC abc A1B2 x_y", "t6.txt")  # words abc,abc,a,b,x,y -> abc 2
# blank line in middle
run("one\n\ntwo\n", "t7.txt")  # lines 3, words 2, tie one/two -> one
