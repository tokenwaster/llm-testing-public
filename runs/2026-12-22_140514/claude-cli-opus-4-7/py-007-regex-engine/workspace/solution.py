def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    return _match(tokens, 0, text, 0)


def _parse(pattern):
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c == '[':
            j = i + 1
            negate = False
            if j < n and pattern[j] == '^':
                negate = True
                j += 1
            chars = set()
            if j >= n or pattern[j] == ']':
                raise ValueError("empty or unclosed character class")
            while j < n and pattern[j] != ']':
                if j + 2 < n and pattern[j + 1] == '-' and pattern[j + 2] != ']':
                    lo = pattern[j]
                    hi = pattern[j + 2]
                    if ord(lo) > ord(hi):
                        raise ValueError("bad range")
                    for k in range(ord(lo), ord(hi) + 1):
                        chars.add(chr(k))
                    j += 3
                else:
                    chars.add(pattern[j])
                    j += 1
            if j >= n:
                raise ValueError("unclosed character class")
            matcher = ('class', chars, negate)
            i = j + 1
        elif c == '.':
            matcher = ('any',)
            i += 1
        elif c in '*+?':
            raise ValueError("quantifier with nothing to repeat")
        else:
            matcher = ('lit', c)
            i += 1
        quant = ''
        if i < n and pattern[i] in '*+?':
            quant = pattern[i]
            i += 1
        tokens.append((matcher, quant))
    return tokens


def _matches_one(matcher, ch):
    kind = matcher[0]
    if kind == 'any':
        return True
    if kind == 'lit':
        return ch == matcher[1]
    if kind == 'class':
        _, chars, negate = matcher
        return (ch not in chars) if negate else (ch in chars)
    return False


def _match(tokens, ti, text, si):
    if ti == len(tokens):
        return si == len(text)
    matcher, quant = tokens[ti]
    if quant == '' or quant == '+':
        if quant == '+':
            if si >= len(text) or not _matches_one(matcher, text[si]):
                return False
            si += 1
        else:
            if quant == '':
                if si >= len(text) or not _matches_one(matcher, text[si]):
                    return False
                return _match(tokens, ti + 1, text, si + 1)
        # fall through to * behavior for remaining
        k = si
        while True:
            if _match(tokens, ti + 1, text, k):
                return True
            if k < len(text) and _matches_one(matcher, text[k]):
                k += 1
            else:
                return False
    elif quant == '*':
        k = si
        while True:
            if _match(tokens, ti + 1, text, k):
                return True
            if k < len(text) and _matches_one(matcher, text[k]):
                k += 1
            else:
                return False
    elif quant == '?':
        if _match(tokens, ti + 1, text, si):
            return True
        if si < len(text) and _matches_one(matcher, text[si]):
            return _match(tokens, ti + 1, text, si + 1)
        return False
    return False
