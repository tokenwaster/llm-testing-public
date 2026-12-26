import sys, os, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from textstats import summarize
from textstats.core import summarize as core_summarize
from textstats.helpers import clean, tokenize, PUNCT

# --- behaviour of the primitives -------------------------------------------
print("clean('12.30') =", repr(clean("12.30")), "-> len", len(clean("12.30")))
print("clean('...dog...') =", repr(clean("...dog...")))
print("tokenize('a  b\\tc\\nd') =", tokenize("a  b\tc\nd"))
print("tokenize('') =", tokenize(""), "| tokenize('   ') =", tokenize("   "))

# Only the listed characters are punctuation; anything else is word material.
for tok, exp in [("---", "---"), ("@@@", "@@@"), ("...", ""), ("(x)", "x"),
                 ("''", ""), ("\"\"\"", ""), ("don't", "don't"), ("...dog...", "dog")]:
    print(f"  clean({tok!r}) = {clean(tok)!r} (expected {exp!r})")
    assert clean(tok) == exp, (tok, clean(tok), exp)

# --- spec-driven cases ------------------------------------------------------
checks = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("\t\t\n\n", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... , ; : ! ? \" ' ( ) ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("a", {"words": 1, "unique": 1, "avg_len": 1.0}),
    ("hello", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello   world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello\tworld\nfoo", {"words": 3, "unique": 3, "avg_len": 4.33}),
    ("a\x0bb\x0cc\rd", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("\n\na\n\t\n b \n\n", {"words": 2, "unique": 2, "avg_len": 1.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("MiXeD mixed MIXED", {"words": 3, "unique": 1, "avg_len": 5.0}),
    ("...dog...", {"words": 1, "unique": 1, "avg_len": 3.0}),
    ("((((word))))", {"words": 1, "unique": 1, "avg_len": 4.0}),
    ("word. .word", {"words": 2, "unique": 1, "avg_len": 4.0}),
    ("(Hello) HELLO hello. 'hello'", {"words": 4, "unique": 1, "avg_len": 5.0}),
    ("Hello , world !", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("a, b; c: d! e? f\" g' h( i)", {"words": 9, "unique": 9, "avg_len": 1.0}),
    # internal punctuation is preserved (only edges are stripped)
    ("don't", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("e-mail", {"words": 1, "unique": 1, "avg_len": 6.0}),
    ("a-b-c", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("12.30", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("12.30 12.30", {"words": 2, "unique": 1, "avg_len": 5.0}),
    ("123 45 6", {"words": 3, "unique": 3, "avg_len": 2.0}),
    # characters outside the listed set are word material, not punctuation
    ("---", {"words": 1, "unique": 1, "avg_len": 3.0}),
    ("@@@ ### $$$", {"words": 3, "unique": 3, "avg_len": 3.0}),
    ("a @@@ b ###", {"words": 4, "unique": 4, "avg_len": 2.0}),
    ("... --- ??? ...", {"words": 1, "unique": 1, "avg_len": 3.0}),
    # rounding to 2 decimals
    ("aaa bbbbb", {"words": 2, "unique": 2, "avg_len": 4.0}),
    ("aa bbbb", {"words": 2, "unique": 2, "avg_len": 3.0}),
    ("a b", {"words": 2, "unique": 2, "avg_len": 1.0}),
    # unicode letters survive stripping
    ("café café", {"words": 2, "unique": 1, "avg_len": 4.0}),
    ("One two two THREE three three",
     {"words": 6, "unique": 3, "avg_len": 4.0}),
]

failed = 0
for text, expected in checks:
    got = summarize(text)
    ok = (got == expected and isinstance(got["words"], int)
          and isinstance(got["unique"], int) and isinstance(got["avg_len"], float)
          and not isinstance(got["avg_len"], bool))
    failed += 0 if ok else 1
    print(f"{'PASS' if ok else 'FAIL'} {text!r}\n     got={got!r} exp={expected!r}")

# result shape / key order / API surface unchanged
r = summarize("Hello, World!")
assert list(r) == ["words", "unique", "avg_len"], list(r)
assert r == {"words": 2, "unique": 2, "avg_len": 5.0}
print("key order:", list(r), "| types:", {k: type(v).__name__ for k, v in r.items()})

import textstats
print("__all__:", textstats.__all__, "| PUNCT:", repr(PUNCT))
assert textstats.__all__ == ["summarize"] and textstats.summarize is core_summarize
for fn, params in [(tokenize, ["text"]), (clean, ["token"]), (summarize, ["text"]),
                   (core_summarize, ["text"])]:
    assert list(inspect.signature(fn).parameters) == params, fn.__name__
    print(f"signature ok: {fn.__name__}{tuple(params)}")

print(f"\n{failed} of {len(checks)} edge cases failed")
sys.exit(1 if failed else 0)
