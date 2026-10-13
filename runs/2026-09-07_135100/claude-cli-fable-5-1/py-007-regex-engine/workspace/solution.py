class _Token:
    __slots__ = ("kind", "chars", "negate", "quant")

    def __init__(self, kind, chars=None, negate=False):
        self.kind = kind          # "lit", "any", "class"
        self.chars = chars        # for lit: the char; for class: a set of chars
        self.negate = negate
        self.quant = None         # None, "*", "+", "?"

    def matches(self, ch):
        if self.kind == "any":
            return True
        if self.kind == "lit":
            return ch == self.chars
        return (ch in self.chars) != self.negate


def _parse_class(pattern, i):
    """Parse a character class starting at pattern[i] == '['. Returns (token, next_index)."""
    n = len(pattern)
    i += 1
    negate = False
    if i < n and pattern[i] == "^":
        negate = True
        i += 1
    chars = set()
    start = i
    while i < n and pattern[i] != "]":
        c = pattern[i]
        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            lo, hi = c, pattern[i + 2]
            if ord(lo) > ord(hi):
                raise ValueError("invalid range %r-%r in character class" % (lo, hi))
            for code in range(ord(lo), ord(hi) + 1):
                chars.add(chr(code))
            i += 3
        else:
            chars.add(c)
            i += 1
    if i >= n:
        raise ValueError("unclosed character class")
    if i == start:
        raise ValueError("empty character class")
    return _Token("class", chars, negate), i + 1


def _parse(pattern):
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in "*+?":
            if not tokens or tokens[-1].quant is not None:
                raise ValueError("quantifier %r has nothing to repeat" % c)
            tokens[-1].quant = c
            i += 1
        elif c == "[":
            tok, i = _parse_class(pattern, i)
            tokens.append(tok)
        elif c == "]":
            # Unmatched closing bracket: treat as literal.
            tokens.append(_Token("lit", c))
            i += 1
        elif c == ".":
            tokens.append(_Token("any"))
            i += 1
        else:
            tokens.append(_Token("lit", c))
            i += 1
    return tokens


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    ntok = len(tokens)
    ntext = len(text)
    memo = {}

    def rec(ti, si):
        key = (ti, si)
        if key in memo:
            return memo[key]
        if ti == ntok:
            result = si == ntext
        else:
            tok = tokens[ti]
            q = tok.quant
            if q is None:
                result = si < ntext and tok.matches(text[si]) and rec(ti + 1, si + 1)
            elif q == "?":
                result = rec(ti + 1, si) or (
                    si < ntext and tok.matches(text[si]) and rec(ti + 1, si + 1)
                )
            else:
                # '*' or '+': find the maximal run, then backtrack greedily.
                k = si
                while k < ntext and tok.matches(text[k]):
                    k += 1
                min_count = 1 if q == "+" else 0
                result = False
                pos = k
                while pos - si >= min_count:
                    if rec(ti + 1, pos):
                        result = True
                        break
                    pos -= 1
        memo[key] = result
        return result

    return rec(0, 0)
