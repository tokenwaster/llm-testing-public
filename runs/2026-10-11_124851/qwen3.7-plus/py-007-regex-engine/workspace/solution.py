def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    return _match(tokens, 0, text, 0)


def _parse(pattern):
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        if pattern[i] == '[':
            j = i + 1
            negated = False
            if j < n and pattern[j] == '^':
                negated = True
                j += 1
            if j >= n:
                raise ValueError("Unclosed character class")
            chars = set()
            # A ']' immediately after '[' or '[^' is treated as a literal member
            if j < n and pattern[j] == ']':
                chars.add(']')
                j += 1
            while j < n and pattern[j] != ']':
                if (j + 2 < n and pattern[j + 1] == '-'
                        and pattern[j + 2] != ']'):
                    start_c = pattern[j]
                    end_c = pattern[j + 2]
                    if ord(start_c) > ord(end_c):
                        raise ValueError(
                            f"Invalid character range: {start_c}-{end_c}")
                    for code in range(ord(start_c), ord(end_c) + 1):
                        chars.add(chr(code))
                    j += 3
                else:
                    chars.add(pattern[j])
                    j += 1
            if j >= n:
                raise ValueError("Unclosed character class")
            i = j + 1  # skip closing ']'
            quantifier = None
            if i < n and pattern[i] in '*+?':
                quantifier = pattern[i]
                i += 1
            tokens.append(('class', chars, negated, quantifier))
        elif pattern[i] == '.':
            i += 1
            quantifier = None
            if i < n and pattern[i] in '*+?':
                quantifier = pattern[i]
                i += 1
            tokens.append(('dot', None, None, quantifier))
        elif pattern[i] in '*+?':
            raise ValueError(
                f"Quantifier '{pattern[i]}' without preceding element")
        else:
            ch = pattern[i]
            i += 1
            quantifier = None
            if i < n and pattern[i] in '*+?':
                quantifier = pattern[i]
                i += 1
            tokens.append(('literal', ch, None, quantifier))
    return tokens


def _match(tokens, ti, text, si):
    if ti == len(tokens):
        return si == len(text)

    ttype, val, negated, quantifier = tokens[ti]

    def matches_char(c):
        if ttype == 'dot':
            return True
        if ttype == 'literal':
            return c == val
        # class
        in_class = c in val
        return (not in_class) if negated else in_class

    if quantifier == '*':
        # Greedy: find maximum number of matching chars, then backtrack
        k = si
        while k < len(text) and matches_char(text[k]):
            k += 1
        while k >= si:
            if _match(tokens, ti + 1, text, k):
                return True
            k -= 1
        return False

    if quantifier == '+':
        k = si
        while k < len(text) and matches_char(text[k]):
            k += 1
        while k > si:
            if _match(tokens, ti + 1, text, k):
                return True
            k -= 1
        return False

    if quantifier == '?':
        # Greedy: try consuming one char first, then zero
        if si < len(text) and matches_char(text[si]):
            if _match(tokens, ti + 1, text, si + 1):
                return True
        return _match(tokens, ti + 1, text, si)

    # No quantifier: must match exactly one character
    if si < len(text) and matches_char(text[si]):
        return _match(tokens, ti + 1, text, si + 1)
    return False
