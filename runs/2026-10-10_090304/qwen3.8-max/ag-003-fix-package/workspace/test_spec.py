"""Pytest-style checks for textstats.summarize.

Run with `pytest test_spec.py` or `python test_spec.py`.
(verify_spec.py is a standalone script covering the same cases.)
"""

from textstats import summarize


def test_empty_input_does_not_raise():
    assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}


def test_whitespace_only_input():
    assert summarize(" \t\n\r\f\v ") == {"words": 0, "unique": 0, "avg_len": 0.0}


def test_punctuation_only_tokens_are_not_words():
    assert summarize("... !!! ???") == {"words": 0, "unique": 0, "avg_len": 0.0}
    assert summarize("hello ... world") == {"words": 2, "unique": 2, "avg_len": 5.0}


def test_splits_on_any_whitespace():
    assert summarize("hello\tworld\nhello") == {"words": 3, "unique": 2, "avg_len": 5.0}
    assert summarize("a   b\t\tc\n\nd") == {"words": 4, "unique": 4, "avg_len": 1.0}


def test_unique_is_case_insensitive_and_ignores_edge_punctuation():
    assert summarize("Dog. dog DOG") == {"words": 3, "unique": 1, "avg_len": 3.0}
    assert summarize('"Dog," dog! (DOG)') == {"words": 3, "unique": 1, "avg_len": 3.0}


def test_internal_punctuation_is_kept():
    assert summarize("don't don't") == {"words": 2, "unique": 1, "avg_len": 5.0}
    assert summarize("quick-brown") == {"words": 1, "unique": 1, "avg_len": 11.0}


def test_avg_len_rounded_to_two_decimals():
    assert summarize("one two three") == {"words": 3, "unique": 3, "avg_len": 3.67}
    assert summarize("a bb ccc") == {"words": 3, "unique": 3, "avg_len": 2.0}


def test_result_types():
    r = summarize("Hello world")
    assert isinstance(r["words"], int)
    assert isinstance(r["unique"], int)
    assert isinstance(r["avg_len"], float)
    assert isinstance(summarize("")["avg_len"], float)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("PASS", name)
    print("all tests passed")
