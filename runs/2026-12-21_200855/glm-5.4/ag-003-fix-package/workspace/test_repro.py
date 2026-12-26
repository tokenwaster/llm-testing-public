from textstats import summarize

cases = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog.  dog, DOG!", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("Hello\tworld\nagain  here", {"words": 4, "unique": 4, "avg_len": 4.75}),
    ("... !!! ???", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ('"Quoted" (word) said: "hi!"', {"words": 4, "unique": 4, "avg_len": 4.0}),
    ("a b a b", {"words": 4, "unique": 2, "avg_len": 1.0}),
    ("hello, Hello! HELLO?", {"words": 3, "unique": 1, "avg_len": 5.0}),
    ("don't stop (now).", {"words": 3, "unique": 3, "avg_len": 4.0}),
    ("One, two. TWO! three...", {"words": 4, "unique": 3, "avg_len": 3.5}),
    ("Mixed CASE words case", {"words": 4, "unique": 3, "avg_len": 4.5}),
    ("(a) (A) (b) (B)!", {"words": 4, "unique": 2, "avg_len": 1.0}),
]

failures = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:  # noqa: BLE001
        failures += 1
        print(f"FAIL {text!r}: raised {type(e).__name__}: {e}")
        continue
    if got != expected:
        failures += 1
        print(f"FAIL {text!r}: got {got}, expected {expected}")
    elif not isinstance(got["avg_len"], float):
        failures += 1
        print(f"FAIL {text!r}: avg_len is {type(got['avg_len']).__name__}, expected float")
    else:
        print(f"ok   {text!r}: {got}")

print("failures:", failures)
raise SystemExit(1 if failures else 0)
