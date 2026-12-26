"""Full-string matching for a small regex subset, without the `re` module."""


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
                raise ValueError(f"invalid range {low}-{high}")
            i += 3
        else:
            i += 1
        ranges.append((low, high))

    if i >= n:
        raise ValueError("unclosed character class")
    if not ranges:
        raise ValueError("empty character class")

    def predicate(char: str) -> bool:
        return any(low <= char <= high for low, high in ranges) != negated

    return predicate, i + 1


def _parse(pattern: str):
    """Turn the pattern into a list of (predicate, quantifier) pairs."""
    tokens = []
    i = 0
    while i < len(pattern):
        char = pattern[i]
        if char in "*+?":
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
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1
        tokens.append((predicate, quantifier))
    return tokens


def match(pattern: str, text: str) -> bool:
    """Return True if `pattern` matches the entire `text`."""
    tokens = _parse(pattern)
    # Track every text position reachable after each token. This explores all
    # backtracking choices in O(len(pattern) * len(text)) without recursion.
    positions = {0}
    for predicate, quantifier in tokens:
        following = set(positions) if quantifier in ("*", "?") else set()
        if quantifier in ("", "?"):
            following.update(
                i + 1 for i in positions if i < len(text) and predicate(text[i])
            )
        else:
            active = False
            for i, char in enumerate(text):
                active = (active or i in positions) and predicate(char)
                if active:
                    following.add(i + 1)
        positions = following
        if not positions:
            # The whole pattern has already been validated by _parse.
            return False
    return len(text) in positions
