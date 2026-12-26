"""A small regular-expression matcher built from scratch.

Supported pattern syntax (a match must cover the ENTIRE text):

    x       literal character
    .       any single character
    x*      zero or more of the preceding element
    x+      one or more of the preceding element
    x?      zero or one of the preceding element
    [abc]   character class
    [a-z]   character class with ranges
    [^abc]  negated character class

Quantifiers may also follow a character class.  Malformed patterns
(unterminated '[', a quantifier with nothing to repeat, repeated
quantifiers, invalid ranges) raise ValueError.

No `re` module (or any other regex library) is used: the matcher is a
hand-written recursive-backtracking engine with memoization.
"""

_QUANTIFIERS = ("*", "+", "?")


def _parse(pattern):
    """Compile `pattern` into a list of (element, quantifier) tokens.

    `element` describes how to match ONE character:
        ('lit', ch)            -- the exact character ch
        ('any',)               -- any character at all
        ('class', neg, items)  -- character class
    `quantifier` is None or one of '*', '+', '?'.
    """
    tokens = []
    i, n = 0, len(pattern)
    while i < n:
        ch = pattern[i]
        if ch in _QUANTIFIERS:
            if not tokens:
                raise ValueError(
                    "quantifier %r has nothing to repeat (index %d)" % (ch, i)
                )
            element, prev = tokens[-1]
            if prev is not None:
                raise ValueError("multiple repeat %r (index %d)" % (ch, i))
            tokens[-1] = (element, ch)
            i += 1
        elif ch == "[":
            element, i = _parse_class(pattern, i)
            tokens.append((element, None))
        elif ch == ".":
            tokens.append((("any",), None))
            i += 1
        else:
            tokens.append((("lit", ch), None))
            i += 1
    return tokens


def _parse_class(pattern, start):
    """Parse a character class starting at pattern[start] == '['.

    Returns (element, next_index).  Raises ValueError if malformed.
    """
    n = len(pattern)
    i = start + 1
    negated = False
    if i < n and pattern[i] == "^":
        negated = True
        i += 1
    items = []
    first = True
    while True:
        if i >= n:
            raise ValueError("unterminated character class (index %d)" % start)
        ch = pattern[i]
        # ']' closes the class, except as the very first item (literal).
        if ch == "]" and not first:
            i += 1
            break
        first = False
        i += 1
        # A '-' forms a range unless it is the last thing before ']'.
        if i + 1 < n and pattern[i] == "-" and pattern[i + 1] != "]":
            hi = pattern[i + 1]
            if ord(hi) < ord(ch):
                raise ValueError(
                    "bad character range %s-%s (index %d)" % (ch, hi, i - 1)
                )
            items.append((ch, hi))
            i += 2
        else:
            items.append(ch)
    return ("class", negated, items), i


def _element_matches(element, ch):
    """Does the single text character `ch` satisfy `element`?"""
    kind = element[0]
    if kind == "lit":
        return element[1] == ch
    if kind == "any":
        return True
    # character class
    _, negated, items = element
    hit = False
    for item in items:
        if isinstance(item, tuple):          # (lo, hi) inclusive range
            if item[0] <= ch <= item[1]:
                hit = True
                break
        elif item == ch:                      # single literal character
            hit = True
            break
    return hit != negated


def _match_here(tokens, ti, pos, text, memo):
    """Recursive backtracking: can tokens[ti:] match text[pos:] exactly?"""
    if ti == len(tokens):
        return pos == len(text)
    key = (ti, pos)
    cached = memo.get(key)
    if cached is not None:
        return cached
    element, quant = tokens[ti]
    n = len(text)
    matched = False
    if quant is None:
        if pos < n and _element_matches(element, text[pos]):
            matched = _match_here(tokens, ti + 1, pos + 1, text, memo)
    elif quant == "?":
        if pos < n and _element_matches(element, text[pos]):
            matched = _match_here(tokens, ti + 1, pos + 1, text, memo)
        if not matched:
            matched = _match_here(tokens, ti + 1, pos, text, memo)
    else:  # '*' or '+'
        # Greedily find how many characters this element can consume ...
        end = pos
        while end < n and _element_matches(element, text[end]):
            end += 1
        least = 1 if quant == "+" else 0
        count = end - pos
        # ... then backtrack from the greedy count down to the minimum.
        while count >= least and not matched:
            matched = _match_here(tokens, ti + 1, pos + count, text, memo)
            count -= 1
    memo[key] = matched
    return matched


def match(pattern: str, text: str) -> bool:
    """Return True iff `pattern` matches the ENTIRE `text`."""
    tokens = _parse(pattern)
    return _match_here(tokens, 0, 0, text, {})


if __name__ == "__main__":
    # quick sanity checks
    assert match("", "")
    assert not match("", "a")
    assert match("abc", "abc")
    assert not match("abc", "xabc")
    assert match("a*b", "b")
    assert match("a*b", "aaab")
    assert not match("a*b", "aacb")
    assert match("a+b", "ab")
    assert not match("a+b", "b")
    assert match("colou?r", "color")
    assert match("colou?r", "colour")
    assert match(".", "x")
    assert not match(".", "")
    assert match(".*", "anything")
    assert match("[abc]+", "cab")
    assert not match("[^abc]", "a")
    assert match("[a-z0-9]+", "abc123")
    assert not match("[a-z0-9]+", "abc!")
    assert match("[a-z]*x", "x")
    for bad in ("[abc", "*a", "a**", "[z-a]"):
        try:
            match(bad, "abc")
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError for %r" % bad)
    print("all tests passed")
