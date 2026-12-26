from textstats import summarize

def test():
    # Test 1: Multiple whitespace and punctuation-only tokens
    # "Dog." and "dog" should be same, "!!" should be ignored.
    # Words: ["Dog", "dog"] -> count 2. Unique: ["dog"] -> count 1.
    # Avg len: (3+3)/2 = 3.0
    res1 = summarize("Dog.  dog  !!")
    print(f"Test 1: {res1}")
    assert res1 == {"words": 2, "unique": 1, "avg_len": 3.0}

    # Test 2: Case sensitivity and newlines
    # Words: ["Hello", "world"] -> count 2. Unique: ["hello", "world"] -> count 2.
    # Avg len: (5+5)/2 = 5.0
    res2 = summarize("Hello\nworld")
    print(f"Test 2: {res2}")
    assert res2 == {"words": 2, "unique": 2, "avg_len": 5.0}

    # Test 3: Empty input
    res3 = summarize("")
    print(f"Test 3: {res3}")
    assert res3 == {"words": 0, "unique": 0, "avg_len": 0.0}

    # Test 4: Only punctuation
    res4 = summarize("!!! ??? ...")
    print(f"Test 4: {res4}")
    assert res4 == {"words": 0, "unique": 0, "avg_len": 0.0}

    # Test 5: Multiple punctuation at ends
    res5 = summarize("...Word...   WORD!!!")
    print(f"Test 5: {res5}")
    assert res5 == {"words": 2, "unique": 1, "avg_len": 4.0}

if __name__ == "__main__":
    test()
