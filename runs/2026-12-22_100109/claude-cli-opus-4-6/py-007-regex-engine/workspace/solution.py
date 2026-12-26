def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    return _match(tokens, 0, text, 0)


def _parse(pattern):
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in ('*', '+', '?'):
            if not tokens or tokens[-1][0] == 'quantifier':
                raise ValueError(f"Nothing to quantify before '{c}'")
            prev = tokens.pop()
            tokens.append(('quantifier', c, prev))
            i += 1
        elif c == '[':
            j = i + 1
            if j < n and pattern[j] == '^':
                negated = True
                j += 1
            else:
                negated = False
            chars = set()
            if j >= n:
                raise ValueError("Unclosed '['")
            while j < n and pattern[j] != ']':
                if j + 2 < n and pattern[j + 1] == '-' and pattern[j + 2] != ']':
                    lo, hi = pattern[j], pattern[j + 2]
                    for o in range(ord(lo), ord(hi) + 1):
                        chars.add(chr(o))
                    j += 3
                else:
                    chars.add(pattern[j])
                    j += 1
            if j >= n:
                raise ValueError("Unclosed '['")
            tokens.append(('class', negated, chars))
            i = j + 1
        elif c == '.':
            tokens.append(('dot',))
            i += 1
        else:
            tokens.append(('lit', c))
            i += 1
    return tokens


def _match_one(token, text, ti):
    if ti >= len(text):
        return False
    kind = token[0]
    if kind == 'lit':
        return text[ti] == token[1]
    if kind == 'dot':
        return True
    if kind == 'class':
        negated, chars = token[1], token[2]
        return (text[ti] in chars) != negated
    return False


def _match(tokens, pi, text, ti):
    if pi == len(tokens):
        return ti == len(text)

    token = tokens[pi]

    if token[0] == 'quantifier':
        qtype, elem = token[1], token[2]
        if qtype == '*':
            return _match_star(elem, tokens, pi + 1, text, ti)
        elif qtype == '+':
            if not _match_one(elem, text, ti):
                return False
            return _match_star(elem, tokens, pi + 1, text, ti + 1)
        elif qtype == '?':
            if _match(tokens, pi + 1, text, ti):
                return True
            if _match_one(elem, text, ti):
                return _match(tokens, pi + 1, text, ti + 1)
            return False

    if _match_one(token, text, ti):
        return _match(tokens, pi + 1, text, ti + 1)
    return False


def _match_star(elem, tokens, next_pi, text, ti):
    # Try matching zero occurrences first, then greedily
    # Use greedy approach for correctness with backtracking
    count = 0
    while ti + count <= len(text) and (count == 0 or _match_one(elem, text, ti + count - 1)):
        count += 1
    # Backtrack from max matches down to 0
    for c in range(count - 1, -1, -1):
        if _match(tokens, next_pi, text, ti + c):
            return True
    return False
