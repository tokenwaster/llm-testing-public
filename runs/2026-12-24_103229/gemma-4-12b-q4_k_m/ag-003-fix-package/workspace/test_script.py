from textstats import summarize

def test_summarize():
    # Test 1: Basic functionality
    res1 = summarize("Hello world")
    print(f"Test 1 ('Hello world'): {res1}")
    assert res1 == {"words": 2, "unique": 2, "avg_len": 5.0}

    # Test 2: Multiple spaces and newlines
    res2 = summarize("Hello   world\nnew line")
    print(f"Test 2 ('Hello   world\nnew line'): {res2}")
    # "Hello" (5), "world" (5), "new" (3), "line" (4)
    # total length = 17, words = 4, avg = 17/4 = 4.25
    assert res2 == {"words": 4, "unique": 4, "avg_len": 4.25}

    # Test 3: Punctuation and case-insensitivity
    res3 = summarize("Dog. dog, DOG!")
    print(f"Test 3 ('Dog. dog, DOG!'): {res3}")
    # "Dog.", "dog,", "DOG!" all become "dog" after stripping punctuation.
    # All are "dog" after lowercasing.
    # unique should be 1.
    assert res3 == {"words": 3, "unique": 1, "avg_len": 3.0}

    # Test 4: Only punctuation
    res4 = summarize("!!! ??? ...")
    print(f"Test 4 ('!!! ??? ...'): {res4}")
    # "!!!", "???", "..." are all stripped to empty strings and should not count as words.
    assert res4 == {"words": 0, "unique": 0, "avg_len": 0.0}

    # Test 5: Empty string
    res5 = summarize("")
    print(f"Test 5 (''): {res5}")
    assert res5 == {"words": 0, "unique": 0, "avg_len": 0.0}

    # Test 6: Mixed punctuation and cases
    res6 = summarize("The Dog. and the DOG.")
    print(f"Test 6 ('The Dog. and the DOG.'): {res6}")
    # "The", "Dog.", "and", "the", "DOG."
    # "The" and "the" are same word (case-insensitive).
    # "Dog." and "DOG." are same word (case-insensitive).
    # "and" is a word.
    # Total words: 5. Unique: 3 ("the", "dog", "and").
    # Lengths: "the"(3), "dog"(3), "and"(3), "the"(3), "dog"(3).
    # Sum: 15. 15/5 = 3.0.
    assert res6 == {"words": 5, "unique": 3, "avg_len": 3.0}

if __name__ == "__main__":
    test_summarize()
    print("All tests passed!")
