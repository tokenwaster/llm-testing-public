from textstats import summarize

tests = [
    ("", {"words":0,"unique":0,"avg_len":0.0}),
    ("Hello world", {"words":2,"unique":2,"avg_len":5.0}),
    ("  Hello   world  \n\t", {"words":2,"unique":2,"avg_len":5.0}),
    ("Dog. dog, DOG!", {"words":3,"unique":1,"avg_len":3.0}),
    ("!!! ???", {"words":0,"unique":0,"avg_len":0.0}),
    ("Hello, world!", {"words":2,"unique":2,"avg_len":5.0}),
    ("Hello\tworld\nnew", {"words":3,"unique":3,"avg_len":4.67}), # (5+5+3)/3=4.333? Wait hello 5, world5, new3 =>13/3=4.333... let's compute
]

# Actually compute expected correctly
tests = [
    ("", {"words":0,"unique":0,"avg_len":0.0}),
    ("Hello world", {"words":2,"unique":2,"avg_len":5.0}),
    ("  Hello   world  \n\t", {"words":2,"unique":2,"avg_len":5.0}),
    ("Dog. dog, DOG!", {"words":3,"unique":1,"avg_len":3.0}),
    ("!!! ???", {"words":0,"unique":0,"avg_len":0.0}),
    ("Hello, world!", {"words":2,"unique":2,"avg_len":5.0}),
    ("Hello\tworld\nnew", {"words":3,"unique":3,"avg_len":4.33}), # 13/3=4.333...
]

for i, (inp, expected) in enumerate(tests):
    try:
        result = summarize(inp)
        ok = result == expected
        print(f"Test {i}: {'PASS' if ok else 'FAIL'}")
        print(f"  input: {repr(inp)}")
        print(f"  expected: {expected}")
        print(f"  got: {result}")
    except Exception as e:
        print(f"Test {i}: ERROR {e}")
        print(f"  input: {repr(inp)}")
        print(f"  expected: {expected}")

