import sys


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)

    # Memoized recursive backtracking for typical inputs; DP fallback avoids
    # deep recursion on very large inputs.
    if len(text) <= 1000 and len(tokens) <= 1000:
        return _match_recursive(tokens, text)
    return _match_dp(tokens, text)


def _parse(pattern: str):
    tokens = []
    i = 0
    n = len(pattern)

    while i < n:
        c = pattern[i]

        if c in "*+?":
            raise ValueError("quantifier must follow an expression")

        if c == ".":
            atom = ("dot", None)
            i += 1
        elif c == "[":
            atom, i = _parse_class(pattern, i)
        else:
            atom = ("char", c)
            i += 1

        quant = None
        if i < n and pattern[i] in "*+?":
            quant = pattern[i]
            i += 1

        tokens.append((atom[0], atom[1], quant))

    return tokens


def _parse_class(pattern: str, i: int):
    n = len(pattern)
    i += 1  # skip '['

    neg = False
    if i < n and pattern[i] == "^":
        neg = True
        i += 1

    intervals = []

    # Allow ']' as the first member of the class, as in []] or [^]].
    if i < n and pattern[i] == "]":
        intervals.append((ord("]"), ord("]")))
        i += 1

    content_start = i

    while i < n and pattern[i] != "]":
        c = pattern[i]

        # A dash is literal at the start of the class content or just before ']'.
        if c == "-" and (i == content_start or i + 1 >= n or pattern[i + 1] == "]"):
            intervals.append((ord("-"), ord("-")))
            i += 1
            continue

        start = c
        i += 1

        if i < n and pattern[i] == "-" and i + 1 < n and pattern[i + 1] != "]":
            i += 1  # skip range dash
            end = pattern[i]
            i += 1

            if ord(start) > ord(end):
                raise ValueError("character range out of order")

            intervals.append((ord(start), ord(end)))
        else:
            intervals.append((ord(start), ord(start)))

    if i >= n:
        raise ValueError("unclosed character class")

    i += 1  # skip ']'

    if not intervals:
        raise ValueError("empty character class")

    return ("class", (neg, tuple(intervals))), i


def _class_contains(ch: str, class_data) -> bool:
    neg, intervals = class_data
    code = ord(ch)

    for lo, hi in intervals:
        if lo <= code <= hi:
            return not neg

    return neg


def _atom_matches(kind: str, data, ch: str) -> bool:
    if kind == "dot":
        return True
    if kind == "char":
        return ch == data
    return _class_contains(ch, data)


def _match_recursive(tokens, text: str) -> bool:
    n = len(text)
    m = len(tokens)

    sys.setrecursionlimit(max(sys.getrecursionlimit(), n + m + 1000))
    memo = {}

    def dp(ti: int, si: int) -> bool:
        key = (ti, si)
        if key in memo:
            return memo[key]

        if ti == m:
            res = si == n
        else:
            kind, data, quant = tokens[ti]

            if quant is None:
                res = (
                    si < n
                    and _atom_matches(kind, data, text[si])
                    and dp(ti + 1, si + 1)
                )

            elif quant == "?":
                if dp(ti + 1, si):
                    res = True
                else:
                    res = (
                        si < n
                        and _atom_matches(kind, data, text[si])
                        and dp(ti + 1, si + 1)
                    )

            elif quant == "*":
                if dp(ti + 1, si):
                    res = True
                else:
                    res = (
                        si < n
                        and _atom_matches(kind, data, text[si])
                        and dp(ti, si + 1)
                    )

            elif quant == "+":
                if si < n and _atom_matches(kind, data, text[si]):
                    if dp(ti + 1, si + 1):
                        res = True
                    else:
                        res = dp(ti, si + 1)
                else:
                    res = False

            else:
                res = False

        memo[key] = res
        return res

    return dp(0, 0)


def _match_dp(tokens, text: str) -> bool:
    n = len(text)

    dp_next = [False] * (n + 1)
    dp_next[n] = True

    for kind, data, quant in reversed(tokens):
        if kind == "dot":
            can = [True] * n
        elif kind == "char":
            target = data
            can = [ch == target for ch in text]
        else:
            can = [_class_contains(ch, data) for ch in text]

        dp_cur = [False] * (n + 1)

        if quant is None:
            for si in range(n):
                if can[si] and dp_next[si + 1]:
                    dp_cur[si] = True

        elif quant == "?":
            dp_cur[n] = dp_next[n]
            for si in range(n - 1, -1, -1):
                if dp_next[si] or (can[si] and dp_next[si + 1]):
                    dp_cur[si] = True

        elif quant == "*":
            dp_cur[n] = dp_next[n]
            for si in range(n - 1, -1, -1):
                if dp_next[si] or (can[si] and dp_cur[si + 1]):
                    dp_cur[si] = True

        elif quant == "+":
            for si in range(n - 1, -1, -1):
                if can[si] and (dp_next[si + 1] or dp_cur[si + 1]):
                    dp_cur[si] = True

        dp_next = dp_cur

    return dp_next[0]
