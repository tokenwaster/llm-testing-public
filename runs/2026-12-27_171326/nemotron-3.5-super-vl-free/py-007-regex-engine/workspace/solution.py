def match(pattern: str, text: str) -> bool:
    """Report whether *pattern* matches all of *text* (not a substring)."""
    atoms = _compile(pattern)

    n = len(text)
    # dp_next[p] is whether the compiled suffix matches text[p:].
    dp_next = [False] * (n + 1)
    dp_next[n] = True

    for kind, payload, negated, quant in reversed(atoms):
        dp_curr = [False] * (n + 1)

        if quant is None:
            for p in range(n, -1, -1):
                if p < n and _atom_matches(kind, payload, negated, text, p):
                    dp_curr[p] = dp_next[p + 1]

        elif quant == "?":
            for p in range(n, -1, -1):
                if dp_next[p]:
                    dp_curr[p] = True
                elif p < n and _atom_matches(kind, payload, negated, text, p):
                    dp_curr[p] = dp_next[p + 1]

        elif quant == "*":
            for p in range(n, -1, -1):
                if dp_next[p]:
                    dp_curr[p] = True
                elif p < n and _atom_matches(kind, payload, negated, text, p):
                    dp_curr[p] = dp_curr[p + 1]

        else:  # quant == "+"
            for p in range(n, -1, -1):
                if p < n and _atom_matches(kind, payload, negated, text, p):
                    dp_curr[p] = dp_curr[p + 1] or dp_next[p + 1]

        dp_next = dp_curr

    return dp_next[0]


def _compile(pattern: str):
    atoms = []
    i = 0
    n = len(pattern)

    while i < n:
        c = pattern[i]

        if c == "[":
            char_ranges, negated, i = _compile_char_class(pattern, i)
            atom = ("class", tuple(char_ranges), negated, None)
        elif c == ".":
            atom = ("dot", None, False, None)
            i += 1
        elif c in "*+?":
            raise ValueError(f"quantifier {c!r} has no preceding element")
        else:
            atom = ("char", c, False, None)
            i += 1

        if i < n and pattern[i] in "*+?":
            atom = (atom[0], atom[1], atom[2], pattern[i])
            i += 1

        atoms.append(atom)

    return atoms


def _compile_char_class(pattern, i):
    n = len(pattern)
    pos = i + 1
    negated = False

    if pos < n and pattern[pos] == "^":
        negated = True
        pos += 1

    ranges = []
    while pos < n:
        c = pattern[pos]

        if c == "]":
            return ranges, negated, pos + 1

        if pos + 2 < n and pattern[pos + 1] == "-" and pattern[pos + 2] != "]":
            lo = ord(c)
            hi = ord(pattern[pos + 2])
            if lo > hi:
                raise ValueError(f"invalid range [{c}-{pattern[pos + 2]}]")
            ranges.append((lo, hi))
            pos += 3
            continue

        ranges.append((ord(c), ord(c)))
        pos += 1

    raise ValueError("unclosed '['")


def _atom_matches(kind, payload, negated, text, p):
    if kind == "char":
        return text[p] == payload
    if kind == "dot":
        return True

    code = ord(text[p])
    inside = any(lo <= code <= hi for lo, hi in payload)
    return (not inside) if negated else inside
