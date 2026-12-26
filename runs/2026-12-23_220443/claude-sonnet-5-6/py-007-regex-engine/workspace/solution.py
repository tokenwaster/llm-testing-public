"""A small full-match regex engine supporting . * + ? and character classes."""

QUANTIFIERS = "*+?"


def _parse_class(pattern: str, start: int):
    """Parse the class opening at pattern[start]; return (predicate, next_index)."""
    i = start + 1
    n = len(pattern)
    negated = i < n and pattern[i] == "^"
    if negated:
        i += 1

    ranges = []
    while i < n and pattern[i] != "]":
        low = high = pattern[i]
        # A '-' is a range operator only when it has a character on both sides.
        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            high = pattern[i + 2]
            if low > high:
                raise ValueError(f"reversed range {low}-{high}")
            i += 3
        else:
            i += 1
        ranges.append((low, high))

    if i >= n:
        raise ValueError("unclosed character class")
    if not ranges:
        raise ValueError("empty character class")

    def predicate(char):
        return any(low <= char <= high for low, high in ranges) != negated

    return predicate, i + 1


def _parse(pattern: str):
    """Turn the pattern into a list of (predicate, quantifier) tokens."""
    tokens = []
    i = 0
    while i < len(pattern):
        char = pattern[i]
        if char in QUANTIFIERS:
            raise ValueError(f"nothing to repeat at position {i}")
        if char == "[":
            predicate, i = _parse_class(pattern, i)
        else:
            if char == ".":
                predicate = lambda c: True
            else:
                predicate = lambda c, literal=char: c == literal
            i += 1

        quantifier = ""
        if i < len(pattern) and pattern[i] in QUANTIFIERS:
            quantifier = pattern[i]
            i += 1
        tokens.append((predicate, quantifier))
    return tokens


def match(pattern: str, text: str) -> bool:
    """Return True if pattern matches the entire text.

    All backtracking alternatives are tracked at once as a set of token
    positions, which avoids exponential running time and recursion limits.

    Raises ValueError if the pattern is malformed.
    """
    tokens = _parse(pattern)

    def add(states, index):
        """Add a position, plus those reachable by skipping optional tokens."""
        while index not in states:
            states.add(index)
            if index == len(tokens) or tokens[index][1] not in ("*", "?"):
                break
            index += 1

    current = set()
    add(current, 0)

    for char in text:
        following = set()
        for index in current:
            if index == len(tokens):
                continue
            predicate, quantifier = tokens[index]
            if predicate(char):
                if quantifier in ("*", "+"):
                    add(following, index)
                add(following, index + 1)
        if not following:
            return False
        current = following

    return len(tokens) in current
