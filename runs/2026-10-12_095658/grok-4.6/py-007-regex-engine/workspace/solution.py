def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    return _match_tokens(tokens, 0, text, 0)


def _parse(pattern: str):
    tokens = []
    i = 0
    n = len(pattern)

    def parse_class():
        nonlocal i
        i += 1
        if i >= n:
            raise ValueError("unclosed character class")
        negated = False
        if pattern[i] == "^":
            negated = True
            i += 1
        chars = set()
        started = False
        last = None
        while i < n and pattern[i] != "]":
            c = pattern[i]
            if (
                c == "-"
                and started
                and last is not None
                and i + 1 < n
                and pattern[i + 1] != "]"
            ):
                end = pattern[i + 1]
                start = last
                if ord(start) > ord(end):
                    raise ValueError("invalid character range")
                for code in range(ord(start), ord(end) + 1):
                    chars.add(chr(code))
                last = None
                i += 2
            else:
                chars.add(c)
                last = c
                started = True
                i += 1
        if i >= n or pattern[i] != "]":
            raise ValueError("unclosed character class")
        if not started:
            raise ValueError("empty character class")
        i += 1
        return ("class", (chars, negated))

    def parse_atom():
        nonlocal i
        if i >= n:
            raise ValueError("unexpected end of pattern")
        c = pattern[i]
        if c in "*+?":
            raise ValueError("quantifier with nothing before it")
        if c == "[":
            return parse_class()
        i += 1
        if c == ".":
            return ("dot", None)
        return ("lit", c)

    while i < n:
        atom = parse_atom()
        quant = ""
        if i < n and pattern[i] in "*+?":
            quant = pattern[i]
            i += 1
        tokens.append((atom, quant))
    return tokens


def _atom_matches(atom, ch: str) -> bool:
    kind, val = atom
    if kind == "dot":
        return True
    if kind == "lit":
        return ch == val
    chars, negated = val
    inside = ch in chars
    return (not inside) if negated else inside


def _match_tokens(tokens, t_idx: int, text: str, s_idx: int) -> bool:
    if t_idx == len(tokens):
        return s_idx == len(text)

    atom, quant = tokens[t_idx]

    def can_match(j: int) -> bool:
        return j < len(text) and _atom_matches(atom, text[j])

    if quant == "" or quant == "?":
        if can_match(s_idx) and _match_tokens(tokens, t_idx + 1, text, s_idx + 1):
            return True
        if quant == "?":
            return _match_tokens(tokens, t_idx + 1, text, s_idx)
        return False

    min_count = 1 if quant == "+" else 0
    j = s_idx
    while can_match(j):
        j += 1
    while j - s_idx >= min_count:
        if _match_tokens(tokens, t_idx + 1, text, j):
            return True
        j -= 1
    return False
