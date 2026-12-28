def match(pattern: str, text: str) -> bool:
    """Return True iff pattern matches the entire text.

    Supports literals, '.', '*', '+', '?', and character classes
    ([abc], [a-z0-9], [^abc]). No regex library is used.
    Malformed patterns raise ValueError.
    """
    import sys
    need = len(pattern) + len(text) + 1000
    if sys.getrecursionlimit() < need:
        sys.setrecursionlimit(need)

    def parse_class(pattern: str, i: int):
        n = len(pattern)
        if i + 1 >= n:
            raise ValueError("unclosed character class")
        j = i + 1
        negate = False
        if j < n and pattern[j] == '^':
            negate = True
            j += 1
        content = []
        while j < n and pattern[j] != ']':
            content.append(pattern[j])
            j += 1
        if j >= n:
            raise ValueError("unclosed character class")
        if not content:
            raise ValueError("empty character class")
        chars = set()
        k = 0
        m = len(content)
        while k < m:
            if k + 1 < m and content[k + 1] == '-' and k + 2 < m:
                start = content[k]
                end = content[k + 2]
                if ord(start) > ord(end):
                    raise ValueError("invalid character range")
                for code in range(ord(start), ord(end) + 1):
                    chars.add(chr(code))
                k += 3
            else:
                chars.add(content[k])
                k += 1
        return (('class', (chars, negate), None), j + 1)

    atoms = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in '*+?':
            if not atoms or atoms[-1][2] is not None:
                raise ValueError("quantifier must follow a single element")
            atoms[-1] = (atoms[-1][0], atoms[-1][1], c)
            i += 1
        elif c == '.':
            atoms.append(('dot', None, None))
            i += 1
        elif c == '[':
            atom, i = parse_class(pattern, i)
            atoms.append(atom)
        else:
            atoms.append(('literal', c, None))
            i += 1

    atoms_len = len(atoms)
    text_len = len(text)
    memo = {}

    def atom_matches(atom, ch: str) -> bool:
        kind = atom[0]
        if kind == 'literal':
            return ch == atom[1]
        if kind == 'dot':
            return True
        chars, negate = atom[1]
        return (ch in chars) != negate

    def rec(p: int, j: int) -> bool:
        key = (p, j)
        if key in memo:
            return memo[key]
        if p == atoms_len:
            result = j == text_len
        else:
            kind, value, quant = atoms[p]
            if quant is None:
                result = (
                    j < text_len
                    and atom_matches(atoms[p], text[j])
                    and rec(p + 1, j + 1)
                )
            elif quant == '*':
                result = rec(p + 1, j) or (
                    j < text_len
                    and atom_matches(atoms[p], text[j])
                    and rec(p, j + 1)
                )
            elif quant == '+':
                result = (
                    j < text_len
                    and atom_matches(atoms[p], text[j])
                    and (rec(p + 1, j + 1) or rec(p, j + 1))
                )
            elif quant == '?':
                result = rec(p + 1, j) or (
                    j < text_len
                    and atom_matches(atoms[p], text[j])
                    and rec(p + 1, j + 1)
                )
            else:
                result = False
        memo[key] = result
        return result

    return rec(0, 0)
