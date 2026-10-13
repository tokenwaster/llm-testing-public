def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)

    # tokens: list of (kind, data, quant)
    # kind: 'dot' | 'lit' | 'class'
    # data: for lit -> char, for class -> (negated, singles_set, ranges_list), for dot -> None
    # quant: None or '*' or '+' or '?'

    def _matches_one(tok, ch: str) -> bool:
        kind, data, _q = tok
        if kind == 'dot':
            return True
        if kind == 'lit':
            return data == ch
        # class
        negated, singles, ranges = data
        in_set = ch in singles
        if not in_set:
            for lo, hi in ranges:
                if lo <= ch <= hi:
                    in_set = True
                    break
        return (not in_set) if negated else in_set

    import sys
    old_limit = sys.getrecursionlimit()
    try:
        if old_limit < 10000:
            try:
                sys.setrecursionlimit(10000)
            except Exception:
                pass

        def rec(ti: int, si: int) -> bool:
            if ti == len(tokens):
                return si == len(text)
            kind, data, quant = tokens[ti]
            tok = tokens[ti]
            if quant is None:
                if si < len(text) and _matches_one(tok, text[si]):
                    return rec(ti + 1, si + 1)
                return False
            elif quant == '?':
                if si < len(text) and _matches_one(tok, text[si]):
                    if rec(ti + 1, si + 1):
                        return True
                return rec(ti + 1, si)
            elif quant == '*':
                # greedy: collect max run then backtrack
                j = si
                n = len(text)
                while j < n and _matches_one(tok, text[j]):
                    j += 1
                # positions si .. j inclusive
                for pos in range(j, si - 1, -1):
                    if rec(ti + 1, pos):
                        return True
                return False
            elif quant == '+':
                n = len(text)
                if si >= n or not _matches_one(tok, text[si]):
                    return False
                j = si
                while j < n and _matches_one(tok, text[j]):
                    j += 1
                for pos in range(j, si, -1):
                    if rec(ti + 1, pos):
                        return True
                return False
            else:
                raise ValueError("bad quantifier")

        return rec(0, 0)
    finally:
        try:
            sys.setrecursionlimit(old_limit)
        except Exception:
            pass


def _parse(pattern: str):
    tokens = []
    n = len(pattern)
    i = 0
    while i < n:
        c = pattern[i]
        if c in ('*', '+', '?'):
            raise ValueError(f"quantifier '{c}' with nothing before it at position {i}")
        elif c == '[':
            j = pattern.find(']', i + 1)
            if j == -1:
                raise ValueError("unclosed '['")
            if j == i + 1:
                raise ValueError("empty character class '[]'")
            inner = pattern[i + 1:j]
            negated = False
            content_start = 0
            if inner[0] == '^':
                negated = True
                content_start = 1
                if len(inner) == 1:
                    raise ValueError("empty negated class '[^]'")
            content = inner[content_start:]
            # build singles and ranges
            singles = set()
            ranges = []
            m = len(content)
            k = 0
            while k < m:
                if (k + 2 < m + 1 and k + 2 < m and content[k] != '-' and content[k + 1] == '-' and content[k + 2] != '-'):
                    # actually need k+2 < m, checked above
                    start = content[k]
                    end = content[k + 2]
                    if ord(start) > ord(end):
                        raise ValueError(f"invalid range '{start}-{end}'")
                    ranges.append((start, end))
                    k += 3
                else:
                    singles.add(content[k])
                    k += 1
            # check quantifier after class
            quant = None
            if j + 1 < n and pattern[j + 1] in ('*', '+', '?'):
                quant = pattern[j + 1]
                j += 1
            tokens.append(('class', (negated, singles, ranges), quant))
            i = j + 1
        elif c == '.':
            quant = None
            if i + 1 < n and pattern[i + 1] in ('*', '+', '?'):
                quant = pattern[i + 1]
                i += 1
            tokens.append(('dot', None, quant))
            i += 1
        else:
            # literal character (including ']', '^', '$', '\\', '(', etc.)
            quant = None
            if i + 1 < n and pattern[i + 1] in ('*', '+', '?'):
                quant = pattern[i + 1]
                i += 1
            tokens.append(('lit', c, quant))
            i += 1
    return tokens
