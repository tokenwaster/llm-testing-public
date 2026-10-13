def match(pattern: str, text: str) -> bool:
    elements = _parse(pattern)
    return _match(elements, 0, text, 0)


def _find_close_bracket(pattern, start):
    k = start
    while k < len(pattern):
        if pattern[k] == ']':
            return k
        k += 1
    return -1


def _parse_class(inner):
    items = []
    i = 0
    n = len(inner)
    if n == 0:
        raise ValueError("empty character class")
    while i < n:
        c = inner[i]
        if i + 1 < n and inner[i + 1] == '-' and i + 2 < n:
            lo, hi = c, inner[i + 2]
            if ord(lo) > ord(hi):
                raise ValueError("invalid range in character class")
            items.append((lo, hi))
            i += 3
        else:
            items.append((c, c))
            i += 1
    return items


def _parse(pattern):
    elements = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in '*+?':
            raise ValueError("quantifier with no preceding element")
        if c == '[':
            j = i + 1
            negate = False
            if j < n and pattern[j] == '^':
                negate = True
                j += 1
            close = _find_close_bracket(pattern, j)
            if close == -1:
                raise ValueError("unclosed character class")
            items = _parse_class(pattern[j:close])
            elements.append({'type': 'class', 'negate': negate, 'items': items})
            i = close + 1
        elif c == '.':
            elements.append({'type': 'dot'})
            i += 1
        else:
            elements.append({'type': 'char', 'value': c})
            i += 1
        if i < n and pattern[i] in '*+?':
            elements[-1]['quant'] = pattern[i]
            i += 1
        else:
            elements[-1]['quant'] = None
    return elements


def _class_matches(elem, ch):
    matched = False
    for lo, hi in elem['items']:
        if lo <= ch <= hi:
            matched = True
            break
    return (matched != elem['negate'])


def _match_one(elem, ch):
    t = elem['type']
    if t == 'char':
        return ch == elem['value']
    if t == 'dot':
        return True
    return _class_matches(elem, ch)


def _match(elements, ei, text, ti):
    if ei == len(elements):
        return ti == len(text)
    elem = elements[ei]
    q = elem['quant']

    if q is None:
        if ti < len(text) and _match_one(elem, text[ti]):
            return _match(elements, ei + 1, text, ti + 1)
        return False

    if q == '?':
        if _match(elements, ei + 1, text, ti):
            return True
        if ti < len(text) and _match_one(elem, text[ti]):
            return _match(elements, ei + 1, text, ti + 1)
        return False

    if q == '*':
        if _match(elements, ei + 1, text, ti):
            return True
        while ti < len(text) and _match_one(elem, text[ti]):
            ti += 1
            if _match(elements, ei + 1, text, ti):
                return True
        return False

    # q == '+'
    if ti >= len(text) or not _match_one(elem, text[ti]):
        return False
    ti += 1
    while True:
        if _match(elements, ei + 1, text, ti):
            return True
        if ti < len(text) and _match_one(elem, text[ti]):
            ti += 1
        else:
            return False
