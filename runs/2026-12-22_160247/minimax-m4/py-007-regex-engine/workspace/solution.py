"""A small regex-subset matcher implemented without a regex library."""

_LITERAL = 0
_DOT = 1
_CLASS = 2

_QUANTIFIERS = "*+?"


def _parse_character_class(pattern, opening):
    """Parse a class beginning at ``opening`` and return its payload and end."""
    length = len(pattern)
    cursor = opening + 1
    negated = False

    if cursor < length and pattern[cursor] == "^":
        negated = True
        cursor += 1

    content_start = cursor

    # As in conventional regex syntax, a closing bracket immediately after
    # '[' (or '[^') is treated as a class member; another ']' must close it.
    if cursor < length and pattern[cursor] == "]":
        closing = pattern.find("]", cursor + 1)
    else:
        closing = pattern.find("]", cursor)

    if closing == -1:
        raise ValueError("unclosed character class")

    content = pattern[content_start:closing]
    if not content:
        raise ValueError("empty character class")

    intervals = []
    index = 0
    while index < len(content):
        lower = ord(content[index])

        if index + 2 < len(content) and content[index + 1] == "-":
            upper = ord(content[index + 2])
            if lower > upper:
                raise ValueError("descending character range")
            intervals.append((lower, upper))
            index += 3
        else:
            intervals.append((lower, lower))
            index += 1

    return (negated, tuple(intervals)), closing + 1


def _parse_pattern(pattern):
    """Validate and parse a pattern into atom/quantifier tokens."""
    tokens = []
    index = 0
    length = len(pattern)

    while index < length:
        character = pattern[index]

        if character in _QUANTIFIERS:
            raise ValueError("quantifier has no preceding element")

        if character == "[":
            kind = _CLASS
            value, index = _parse_character_class(pattern, index)
        elif character == ".":
            kind = _DOT
            value = None
            index += 1
        else:
            kind = _LITERAL
            value = character
            index += 1

        minimum = 1
        maximum = 1

        if index < length:
            quantifier = pattern[index]
            if quantifier == "*":
                minimum, maximum = 0, None
                index += 1
            elif quantifier == "+":
                minimum, maximum = 1, None
                index += 1
            elif quantifier == "?":
                minimum, maximum = 0, 1
                index += 1

        if index < length and pattern[index] in _QUANTIFIERS:
            raise ValueError("a quantifier cannot follow another quantifier")

        tokens.append((kind, value, minimum, maximum))

    return tokens


def _atom_matches(kind, value, character):
    if kind == _LITERAL:
        return character == value
    if kind == _DOT:
        return True

    negated, intervals = value
    codepoint = ord(character)
    contained = False
    for lower, upper in intervals:
        if lower <= codepoint <= upper:
            contained = True
            break
    return contained != negated


def match(pattern: str, text: str) -> bool:
    """Return whether ``pattern`` matches the entire ``text``."""
    tokens = _parse_pattern(pattern)
    text_length = len(text)

    # suffix[position] says whether the already-processed suffix of the
    # pattern matches text[position:].
    suffix = [False] * (text_length + 1)
    suffix[text_length] = True

    # Tokens are processed from right to left. For each token, run_length at
    # a position is the number of consecutive characters its atom can consume.
    for kind, value, minimum, maximum in reversed(tokens):
        run_length = [0] * (text_length + 1)
        for position in range(text_length - 1, -1, -1):
            if _atom_matches(kind, value, text[position]):
                run_length[position] = run_length[position + 1] + 1

        prefix = [0] * (text_length + 2)
        for position in range(text_length + 1):
            prefix[position + 1] = prefix[position] + (1 if suffix[position] else 0)

        current = [False] * (text_length + 1)
        for position in range(text_length + 1):
            upper = run_length[position]
            if maximum is not None and upper > maximum:
                upper = maximum

            if upper < minimum:
                continue

            first_end = position + minimum
            last_end = position + upper
            current[position] = (
                prefix[last_end + 1] - prefix[first_end] > 0
            )

        suffix = current

    return suffix[0]
