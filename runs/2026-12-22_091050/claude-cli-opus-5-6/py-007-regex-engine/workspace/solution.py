def _parse(pattern):
    """Parse pattern into a list of (negated, ranges, quantifier) tokens.

    `ranges` is a list of (low, high) character pairs. "." is represented as a
    negated empty set, which matches any character.
    """
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in "*+?":
            raise ValueError(f"nothing to repeat at position {i}")
        if c == "[":
            end = pattern.find("]", i + 1)
            if end == -1:
                raise ValueError(f"unclosed character class at position {i}")
            body = pattern[i + 1:end]
            negated = body.startswith("^")
            if negated:
                body = body[1:]
            if not body:
                raise ValueError(f"empty character class at position {i}")
            ranges = _parse_class(body)
            i = end + 1
        elif c == ".":
            negated, ranges = True, []
            i += 1
        else:
            negated, ranges = False, [(c, c)]
            i += 1

        quantifier = ""
        if i < n and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1
        tokens.append((negated, ranges, quantifier))
    return tokens


def _parse_class(body):
    ranges = []
    i = 0
    while i < len(body):
        low = body[i]
        # A "-" is a range operator only when it sits between two characters.
        if i + 2 < len(body) and body[i + 1] == "-":
            high = body[i + 2]
            if low > high:
                raise ValueError(f"bad character range {low}-{high}")
            ranges.append((low, high))
            i += 3
        else:
            ranges.append((low, low))
            i += 1
    return ranges


def match(pattern: str, text: str) -> bool:
    """Return True if pattern matches the entire text.

    Raises ValueError if the pattern is malformed.
    """
    tokens = _parse(pattern)

    # Track every reachable text position after each token. This explores the
    # same choices as backtracking, without exponential blowup or deep recursion.
    n = len(text)
    reachable = [False] * (n + 1)
    reachable[0] = True

    for negated, ranges, quantifier in tokens:
        optional = quantifier in ("*", "?")
        repeat = quantifier in ("*", "+")
        following = [False] * (n + 1)
        following[0] = optional and reachable[0]
        for j in range(1, n + 1):
            ok = optional and reachable[j]
            if not ok and (reachable[j - 1] or (repeat and following[j - 1])):
                ch = text[j - 1]
                ok = any(lo <= ch <= hi for lo, hi in ranges) != negated
            following[j] = ok
        reachable = following
        if not any(reachable):
            return False

    return reachable[n]
