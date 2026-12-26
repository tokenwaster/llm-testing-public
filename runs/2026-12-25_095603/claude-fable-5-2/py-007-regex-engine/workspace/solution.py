def _parse(pattern):
    """Parse pattern into a list of (matcher_fn, quantifier) tokens."""
    if not isinstance(pattern, str):
        raise ValueError("pattern must be a string")

    tokens = []
    i = 0
    n = len(pattern)
    last_quantified = False  # whether the previous token already has a quantifier

    while i < n:
        c = pattern[i]

        if c in "*+?":
            if not tokens or last_quantified:
                raise ValueError(
                    "quantifier %r at position %d has nothing to repeat" % (c, i)
                )
            fn, _ = tokens[-1]
            tokens[-1] = (fn, c)
            last_quantified = True
            i += 1
            continue

        if c == ".":
            tokens.append((_make_any(), None))
            i += 1
        elif c == "[":
            j = i + 1
            negate = False
            if j < n and pattern[j] == "^":
                negate = True
                j += 1
            singles = set()
            ranges = []
            first = True
            while True:
                if j >= n:
                    raise ValueError("unclosed character class starting at %d" % i)
                ch = pattern[j]
                if ch == "]" and not first:
                    break
                first = False
                if j + 2 < n and pattern[j + 1] == "-" and pattern[j + 2] != "]":
                    lo = ch
                    hi = pattern[j + 2]
                    if lo > hi:
                        raise ValueError("bad character range %s-%s" % (lo, hi))
                    ranges.append((lo, hi))
                    j += 3
                else:
                    singles.add(ch)
                    j += 1
            tokens.append((_make_class(negate, singles, ranges), None))
            i = j + 1
        else:
            tokens.append((_make_literal(c), None))
            i += 1

        last_quantified = False

    return tokens


def _make_any():
    def fn(ch):
        return True
    return fn


def _make_literal(c):
    def fn(ch):
        return ch == c
    return fn


def _make_class(negate, singles, ranges):
    singles = frozenset(singles)
    ranges = tuple(ranges)

    def fn(ch):
        found = ch in singles
        if not found:
            for lo, hi in ranges:
                if lo <= ch <= hi:
                    found = True
                    break
        return found != negate
    return fn


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    if not isinstance(text, str):
        raise ValueError("text must be a string")

    n = len(tokens)

    # State i means: tokens[:i] have been fully satisfied so far.
    def closure(states):
        for i in range(n):
            if states[i] and tokens[i][1] in ("*", "?"):
                states[i + 1] = True
        return states

    current = [False] * (n + 1)
    current[0] = True
    closure(current)

    for ch in text:
        nxt = [False] * (n + 1)
        alive = False
        for i in range(n):
            if not current[i]:
                continue
            fn, quant = tokens[i]
            if fn(ch):
                alive = True
                if quant is None or quant == "?":
                    nxt[i + 1] = True
                elif quant == "*":
                    nxt[i] = True
                else:  # '+'
                    nxt[i] = True
                    nxt[i + 1] = True
        if not alive:
            return False
        current = closure(nxt)

    return current[n]
