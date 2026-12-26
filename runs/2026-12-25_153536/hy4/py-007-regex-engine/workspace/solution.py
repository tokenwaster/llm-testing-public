_QUANTIFIERS = frozenset(("*", "+", "?"))


def _parse_pattern(pattern):
    tokens = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]

        if ch in _QUANTIFIERS:
            raise ValueError("quantifier with no preceding element")

        if ch == "[":
            kind, data, i = _parse_class(pattern, i)
        elif ch == ".":
            kind, data = "dot", None
            i += 1
        else:
            kind, data = "literal", ch
            i += 1

        quantifier = ""
        if i < n and pattern[i] in _QUANTIFIERS:
            quantifier = pattern[i]
            i += 1

        tokens.append((kind, data, quantifier))

    return tokens


def _parse_class(pattern, start):
    n = len(pattern)
    j = start + 1
    negated = False

    if j < n and pattern[j] == "^":
        negated = True
        j += 1

    content_start = j

    if content_start >= n:
        raise ValueError("unterminated character class")

    # A ']' as the first class character is a literal, not the close.
    if pattern[content_start] == "]":
        scan_from = content_start + 1
    else:
        scan_from = content_start

    close = None
    for k in range(scan_from, n):
        if pattern[k] == "]":
            close = k
            break

    if close is None:
        raise ValueError("unterminated character class")

    body = pattern[content_start:close]

    if not body:
        raise ValueError("empty character class")

    singles, ranges = _parse_class_body(body)
    return "class", (negated, frozenset(singles), tuple(ranges)), close + 1


def _parse_class_body(body):
    singles = set()
    ranges = []
    k = 0
    length = len(body)

    while k < length:
        start = body[k]
        k += 1

        # Interpret x-y as a range when '-' is between two class characters.
        # A '-' at the end is a literal.
        if k < length and body[k] == "-" and k + 1 < length:
            end = body[k + 1]
            lo = ord(start)
            hi = ord(end)

            if lo > hi:
                raise ValueError("invalid character range")

            ranges.append((lo, hi))
            k += 2
        else:
            singles.add(start)

    return singles, ranges


def _atom_matches(kind, data, char):
    if kind == "dot":
        return True

    if kind == "literal":
        return char == data

    negated, singles, ranges = data
    inside = char in singles

    if not inside:
        value = ord(char)
        for lo, hi in ranges:
            if lo <= value <= hi:
                inside = True
                break

    return (not inside) if negated else inside


def match(pattern: str, text: str) -> bool:
    tokens = _parse_pattern(pattern)
    n = len(text)

    # Bottom-up equivalent of recursive backtracking:
    # next_row[p] means "tokens after the current one match text[p:]".
    next_row = [False] * (n + 1)
    next_row[n] = True

    for token_index in range(len(tokens) - 1, -1, -1):
        kind, data, quantifier = tokens[token_index]
        current = [False] * (n + 1)

        for pos in range(n, -1, -1):
            can_consume = pos < n and _atom_matches(kind, data, text[pos])

            if quantifier == "":
                current[pos] = can_consume and next_row[pos + 1]
            elif quantifier == "?":
                current[pos] = next_row[pos] or (
                    can_consume and next_row[pos + 1]
                )
            elif quantifier == "*":
                current[pos] = next_row[pos] or (
                    can_consume and current[pos + 1]
                )
            elif quantifier == "+":
                current[pos] = can_consume and (
                    current[pos + 1] or next_row[pos + 1]
                )
            else:
                raise ValueError("unknown quantifier")

        next_row = current

    return next_row[0]
