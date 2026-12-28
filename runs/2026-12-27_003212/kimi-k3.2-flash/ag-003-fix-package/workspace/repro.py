import pytest
from textstats import summarize


@pytest.mark.parametrize("text,expected", [
    ("Dog. dog DOG!", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("... , !! ()", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("'quoted' (parentheses) [brackets]", {"words": 3, "unique": 3, "avg_len": 9.0}),
    ("Hello... HELLO... hello", {"words": 3, "unique": 1, "avg_len": 5.0}),
    ("a bb cc", {"words": 3, "unique": 3, "avg_len": 1.67}),
    ("... dog ... DOG, ! cat;", {"words": 3, "unique": 2, "avg_len": 3.0}),
])
def test_summarize(text, expected):
    got = summarize(text)
    assert got == expected
    assert isinstance(got["words"], int)
    assert isinstance(got["unique"], int)
    assert isinstance(got["avg_len"], float)
