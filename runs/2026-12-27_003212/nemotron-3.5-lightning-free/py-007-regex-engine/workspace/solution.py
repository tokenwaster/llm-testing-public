def parse_class_content(content: str) -> tuple:
    """Parse a character class content string into (allowed_set, negate_flag).
    Raises ValueError for empty class or empty class after ^.
    """
    if not content:
        raise ValueError("empty character class")
    negate = False
    if content[0] == '^':
        negate = True
        content = content[1:]
    if not content:
        raise ValueError("empty character class after ^")
    allowed = set()
    i = 0
    while i < len(content):
        if i + 2 < len(content) and content[i+1] == '-':
            start_c = content[i]
            end_c = content[i+2]
            if ord(start_c) <= ord(end_c):
                for code in range(ord(start_c), ord(end_c) + 1):
                    allowed.add(chr(code))
                i += 3
            else:
                allowed.add(content[i])
                i += 1
        else:
            allowed.add(content[i])
            i += 1
    return allowed, negate


def parse_pattern(pattern: str) -> list:
    """Parse a regex pattern into a list of atoms.
    Each atom is (type, data, quantifier).
    Raises ValueError for malformed patterns.
    """
    atoms = []
    i = 0
    n = len(pattern)
    while i < n:
        if pattern[i] in '*+?':
            raise ValueError("quantifier with no preceding element")
        elif pattern[i] == '[':
            j = pattern.find(']', i+1)
            if j == -1:
                raise ValueError("unclosed [")
            content = pattern[i+1:j]
            i = j + 1
            if i < n and pattern[i] in '*+?':
                quant = pattern[i]
                i += 1
            else:
                quant = None
            allowed, negate = parse_class_content(content)
            atoms.append(('class', (allowed, negate), quant))
        elif pattern[i] == '.':
            i += 1
            if i < n and pattern[i] in '*+?':
                quant = pattern[i]
                i += 1
            else:
                quant = None
            atoms.append(('dot', None, quant))
        else:
            c = pattern[i]
            i += 1
            if i < n and pattern[i] in '*+?':
                quant = pattern[i]
                i += 1
            else:
                quant = None
            atoms.append(('literal', c, quant))
    return atoms


def match(pattern: str, text: str) -> bool:
    """Return True if pattern matches the entire text, else False.
    Supports: literal, '.', '*', '+', '?', character classes [abc], ranges [a-z0-9], negation [^abc].
    Malformed patterns raise ValueError.
    """
    atoms = parse_pattern(pattern)
    n_atoms = len(atoms)
    n_text = len(text)

    def _can_match_one(typ, data, ti: int) -> bool:
        if ti >= n_text:
            return False
        if typ == 'literal':
            return text[ti] == data
        elif typ == 'dot':
            return True
        elif typ == 'class':
            allowed, negate = data
            c = text[ti]
            return (c in allowed) ^ negate

    def match_at(pi: int, ti: int) -> bool:
        if pi == n_atoms:
            return ti == n_text
        if ti > n_text:
            return False

        typ, data, quant = atoms[pi]

        if quant is None:
            if not _can_match_one(typ, data, ti):
                return False
            return match_at(pi + 1, ti + 1)

        elif quant == '*':
            # zero or more
            if match_at(pi + 1, ti):
                return True
            if ti < n_text and _can_match_one(typ, data, ti):
                if match_at(pi, ti + 1):
                    return True
            return False

        elif quant == '+':
            # one or more
            if ti >= n_text:
                return False
            if not _can_match_one(typ, data, ti):
                return False
            if match_at(pi + 1, ti + 1):
                return True
            if match_at(pi, ti + 1):
                return True
            return False

        elif quant == '?':
            # zero or one
            if match_at(pi + 1, ti):
                return True
            if ti < n_text and _can_match_one(typ, data, ti):
                if match_at(pi + 1, ti + 1):
                    return True
            return False

    return match_at(0, 0)
