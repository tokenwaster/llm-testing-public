from functools import lru_cache


def _parse_class(pattern: str, start: int):
    """Parse a class beginning at pattern[start], returning its atom and end."""
    i = start + 1
    negated = False

    if i < len(pattern) and pattern[i] == "^":
        negated = True
        i += 1

    body_start = i
    while i < len(pattern) and pattern[i] != "]":
        i += 1

    if i == len(pattern):
        raise ValueError("unclosed character class")

    body = pattern[body_start:i]
    if not body:
        raise ValueError("empty character class")

    # Items are either literal one-character strings or (range_start, range_end).
    items = []
    j = 0
    while j < len(body):
        if j + 2 < len(body) and body[j + 1] == "-":
            lower, upper = body[j], body[j + 2]
            if ord(lower) > ord(upper):
                raise ValueError("invalid descending character range")
            items.append((lower, upper))
            j += 3
        else:
            # A '-' that cannot form a range is treated as a literal.
            items.append(body[j])
            j += 1

    return ("class", (negated, tuple(items))), i + 1


def _parse(pattern: str):
    tokens = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError("quantifier has no preceding element")

        if char == "[":
            atom, i = _parse_class(pattern, i)
        elif char == ".":
            atom = ("dot", None)
            i += 1
        else:
            atom = ("literal", char)
            i += 1

        quantifier = ""
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        tokens.append((atom, quantifier))

    return tokens


def _atom_matches(atom, char: str) -> bool:
    kind, data = atom

    if kind == "literal":
        return char == data
    if kind == "dot":
        return True

    negated, items = data
    found = False
    for item in items:
        if isinstance(item, str):
            if char == item:
                found = True
                break
        else:
            lower, upper = item
            if ord(lower) <= ord(char) <= ord(upper):
                found = True
                break

    return not found if negated else found


def match(pattern: str, text: str) -> bool:
    """Return whether pattern matches the entire text."""
    tokens = _parse(pattern)

    @lru_cache(maxsize=None)
    def backtrack(token_index: int, text_index: int) -> bool:
        if token_index == len(tokens):
            return text_index == len(text)

        atom, quantifier = tokens[token_index]

        if quantifier == "":
            return (
                text_index < len(text)
                and _atom_matches(atom, text[text_index])
                and backtrack(token_index + 1, text_index + 1)
            )

        if quantifier == "?":
            if backtrack(token_index + 1, text_index):
                return True
            return (
                text_index < len(text)
                and _atom_matches(atom, text[text_index])
                and backtrack(token_index + 1, text_index + 1)
            )

        # Every atom consumes exactly one character, so determine the longest
        # run available to '*' or '+', then backtrack over possible lengths.
        maximum = 0
        while (
            text_index + maximum < len(text)
            and _atom_matches(atom, text[text_index + maximum])
        ):
            maximum += 1

        minimum = 1 if quantifier == "+" else 0
        if maximum < minimum:
            return False

        for count in range(maximum, minimum - 1, -1):
            if backtrack(token_index + 1, text_index + count):
                return True

        return False

    return backtrack(0, 0)
