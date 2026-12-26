def match(pattern: str, text: str) -> bool:
    atoms = _parse(pattern)
    return _match_atoms(atoms, 0, text, 0)


# ---------------------------------------------------------------- parsing

def _parse(pattern):
    atoms = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in '*+?':
            raise ValueError("quantifier with nothing to repeat before it")
        if c == '.':
            kind, val = 'dot', None
            i += 1
        elif c == '[':
            val, i = _parse_class(pattern, i)
            kind = 'cls'
        else:
            kind, val = 'lit', c
            i += 1
        q = None
        if i < n and pattern[i] in '*+?':
            q = pattern[i]
            i += 1
        atoms.append((kind, val, q))
    return atoms


def _parse_class(pattern, i):
    n = len(pattern)
    j = i + 1
    neg = False
    if j < n and pattern[j] == '^':
        neg = True
        j += 1
    items = []
    first = True
    closed = False
    while j < n:
        ch = pattern[j]
        if ch == ']' and not first:
            closed = True
            j += 1
            break
        first = False
        lo = ch
        j += 1
        if j < n and pattern[j] == '-' and j + 1 < n and pattern[j + 1] != ']':
            hi = pattern[j + 1]
            j += 2
            if ord(lo) > ord(hi):
                raise ValueError("invalid character range")
            items.append(('range', lo, hi))
        else:
            items.append(('char', lo))
    if not closed:
        raise ValueError("unclosed character class")
    return (items, neg), j


# ---------------------------------------------------------------- matching

def _match_atoms(atoms, ai, text, ti):
    if ai == len(atoms):
        return ti == len(text)
    kind, val, q = atoms[ai]
    if q is None:
        if ti < len(text) and _one(kind, val, text[ti]):
            return _match_atoms(atoms, ai + 1, text, ti + 1)
        return False
    if q == '?':
        if _match_atoms(atoms, ai + 1, text, ti):
            return True
        if ti < len(text) and _one(kind, val, text[ti]):
            if _match_atoms(atoms, ai + 1, text, ti + 1):
                return True
        return False
    if q == '*':
        return _star(atoms, ai, text, ti)
    return _plus(atoms, ai, text, ti)


def _star(atoms, ai, text, ti):
    if _match_atoms(atoms, ai + 1, text, ti):
        return True
    if ti < len(text) and _one(atoms[ai][0], atoms[ai][1], text[ti]):
        return _star(atoms, ai, text, ti + 1)
    return False


def _plus(atoms, ai, text, ti):
    if ti >= len(text) or not _one(atoms[ai][0], atoms[ai][1], text[ti]):
        return False
    if _match_atoms(atoms, ai + 1, text, ti + 1):
        return True
    return _plus(atoms, ai, text, ti + 1)


def _one(kind, val, ch):
    if kind == 'dot':
        return True
    if kind == 'lit':
        return ch == val
    items, neg = val
    inside = _inside(items, ch)
    return (not inside) if neg else inside


def _inside(items, ch):
    for it in items:
        if it[0] == 'char':
            if it[1] == ch:
                return True
        else:
            if it[1] <= ch <= it[2]:
                return True
    return False
