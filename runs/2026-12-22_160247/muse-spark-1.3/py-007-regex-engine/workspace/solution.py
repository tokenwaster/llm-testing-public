def _parse_class(inner):
    # inner is content between [ and ]
    # returns (frozenset_chars, negated)
    if inner == "":
        raise ValueError("empty character class []")
    negated = False
    body = inner
    if body[0] == "^":
        negated = True
        body = body[1:]
        if body == "":
            raise ValueError("empty negated class [^]")
    charset = set()
    L = len(body)
    i = 0
    while i < L:
        c = body[i]
        # '-' as current char is always literal
        if c != "-" and i + 2 < L + 1 and i + 1 < L and body[i + 1] == "-":
            # potential range c to body[i+2], but need i+2 < L
            if i + 2 >= L:
                # '-' at end -> c literal, '-' literal handled next loop
                charset.add(c)
                i += 1
                continue
            end = body[i + 2]
            if end == "-":
                # do not treat as range, treat c as literal
                # e.g. a--b : keep '-' literal handling
                charset.add(c)
                i += 1
                continue
            start = c
            if ord(start) > ord(end):
                raise ValueError(f"invalid range {start}-{end} in class [{inner}]")
            for o in range(ord(start), ord(end) + 1):
                charset.add(chr(o))
            i += 3
        else:
            # literal char (including '-')
            charset.add(c)
            i += 1
    return frozenset(charset), negated


def _parse(pattern):
    tokens = []  # list of (atom, quant) ; atom = ('dot',) | ('lit', ch) | ('class', frozenset, neg)
    n = len(pattern)
    i = 0
    while i < n:
        c = pattern[i]
        if c in "*+?":
            raise ValueError(f"quantifier '{c}' with nothing before it at position {i}")
        elif c == ".":
            atom = ("dot",)
            i += 1
            quant = None
            if i < n and pattern[i] in "*+?":
                quant = pattern[i]
                i += 1
                if i < n and pattern[i] in "*+?":
                    raise ValueError(f"multiple quantifiers at position {i}")
            tokens.append((atom, quant))
        elif c == "[":
            j = pattern.find("]", i + 1)
            if j == -1:
                raise ValueError("unclosed '['")
            inner = pattern[i + 1:j]
            charset, negated = _parse_class(inner)
            atom = ("class", charset, negated)
            i = j + 1
            quant = None
            if i < n and pattern[i] in "*+?":
                quant = pattern[i]
                i += 1
                if i < n and pattern[i] in "*+?":
                    raise ValueError(f"multiple quantifiers at position {i}")
            tokens.append((atom, quant))
        else:
            # literal character (including ']', '^', '$', '(', ')', '|', '\\', etc.)
            atom = ("lit", c)
            i += 1
            quant = None
            if i < n and pattern[i] in "*+?":
                quant = pattern[i]
                i += 1
                if i < n and pattern[i] in "*+?":
                    raise ValueError(f"multiple quantifiers at position {i}")
            tokens.append((atom, quant))
    return tokens


def _atom_match(atom, ch):
    kind = atom[0]
    if kind == "dot":
        return True
    elif kind == "lit":
        return ch == atom[1]
    elif kind == "class":
        _, charset, negated = atom
        hit = ch in charset
        return (not hit) if negated else hit
    return False


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)

    # recursive backtracking with memo to avoid exponential blowup
    memo = {}

    def rec(pi, ti):
        key = (pi, ti)
        if key in memo:
            return memo[key]
        if pi == len(tokens):
            res = (ti == len(text))
            memo[key] = res
            return res
        atom, quant = tokens[pi]
        if quant is None:
            if ti >= len(text):
                memo[key] = False
                return False
            if not _atom_match(atom, text[ti]):
                memo[key] = False
                return False
            res = rec(pi + 1, ti + 1)
            memo[key] = res
            return res
        elif quant == "?":
            # try one then zero
            if ti < len(text) and _atom_match(atom, text[ti]):
                if rec(pi + 1, ti + 1):
                    memo[key] = True
                    return True
            res = rec(pi + 1, ti)
            memo[key] = res
            return res
        elif quant == "*":
            # compute max run
            max_k = 0
            while ti + max_k < len(text) and _atom_match(atom, text[ti + max_k]):
                max_k += 1
            # greedy: longest first
            for k in range(max_k, -1, -1):
                if rec(pi + 1, ti + k):
                    memo[key] = True
                    return True
            memo[key] = False
            return False
        elif quant == "+":
            max_k = 0
            while ti + max_k < len(text) and _atom_match(atom, text[ti + max_k]):
                max_k += 1
            for k in range(max_k, 0, -1):
                if rec(pi + 1, ti + k):
                    memo[key] = True
                    return True
            memo[key] = False
            return False
        else:
            memo[key] = False
            return False

    return rec(0, 0)
