from textstats import summarize

cases = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("a\tb\nc", {"words": 3, "unique": 3, "avg_len": 1.0}),
    ("  multiple   spaces  ", {"words": 2, "unique": 2, "avg_len": 7.0}),
    ("...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("... ... ...", {"words": 0, "unique": 0, "avg_len": 0.0}),  # punct-only tokens
]

all_ok = True
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"EXCEPTION: {type(e).__name__}: {e}"
    status = "OK" if got == expected else "FAIL"
    if status == "FAIL":
        all_ok = False
    print(f"[{status}] text={text!r}")
    if got != expected:
        print(f"       expected={expected}")
        print(f"       got     ={got}")

print("\nALL PASSED" if all_ok else "\nSOME FAILED")
