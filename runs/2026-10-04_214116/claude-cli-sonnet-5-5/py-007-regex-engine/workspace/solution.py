def _parse(pattern):
    tokens = []  # (kind, data, quant)
    i, n = 0, len(pattern)
    while i < n:
        c = pattern[i]
        if c in "*+?":
            raise ValueError("quantifier with nothing to repeat")
        if c == "[":
            i += 1
            neg = False
            if i < n and pattern[i] == "^":
                neg = True
                i += 1
            items = []
            closed = False
            first = True
            while i < n:
                ch = pattern[i]
                if ch == "]" and not first:
                    closed = True
                    i += 1
                    break
                first = False
                if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
                    lo, hi = ch, pattern[i + 2]
                    if lo > hi:
                        raise ValueError("invalid range")
                    items.append((lo, hi))
                    i += 3
                else:
                    items.append((ch, ch))
                    i += 1
            if not closed:
                raise ValueError("unclosed character class")
            tok = ("class", (neg, items))
        elif c == ".":
            tok = ("any", None)
            i += 1
        else:
            tok = ("lit", c)
            i += 1
        quant = ""
        if i < n and pattern[i] in "*+?":
            quant = pattern[i]
            i += 1
            if i < n and pattern[i] in "*+?":
                raise ValueError("repeated quantifier")
        tokens.append((tok[0], tok[1], quant))
    return tokens


def _single(tok, ch):
    kind, data = tok[0], tok[1]
    if kind == "any":
        return True
    if kind == "lit":
        return ch == data
    neg, items = data
    found = any(lo <= ch <= hi for lo, hi in items)
    return found != neg


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    memo = {}

    def go(ti, si):
        key = (ti, si)
        if key in memo:
            return memo[key]
        if ti == len(tokens):
            res = si == len(text)
        else:
            tok = tokens[ti]
            q = tok[2]
            if q == "":
                res = si < len(text) and _single(tok, text[si]) and go(ti + 1, si + 1)
            else:
                lo = 1 if q == "+" else 0
                hi = 1 if q == "?" else len(text) - si
                # count max consecutive matches
                k = 0
                while k < hi and si + k < len(text) and _single(tok, text[si + k]):
                    k += 1
                res = False
                for cnt in range(k, lo - 1, -1):
                    if go(ti + 1, si + cnt):
                        res = True
                        break
        memo[key] = res
        return res

    return go(0, 0)
