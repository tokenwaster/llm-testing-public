from functools import lru_cache


def match(pattern: str, text: str) -> bool:
    """Match the supported regex subset against the entire text."""
    pattern_len = len(pattern)
    tokens = []

    def parse_class(start):
        """Parse a class whose opening '[' is immediately before start."""
        negated = False
        if start < pattern_len and pattern[start] == "^":
            negated = True
            start += 1

        ranges = []
        pos = start

        while pos < pattern_len:
            char = pattern[pos]

            if char == "]":
                if not ranges:
                    raise ValueError("empty character class")
                atom = ("class", (negated, tuple(ranges)))
                return atom, pos + 1

            # A hyphen denotes a range only when it has characters on both
            # sides. At the beginning or end of a class, it is literal.
            if (
                pos + 2 < pattern_len
                and pattern[pos + 1] == "-"
                and pattern[pos + 2] != "]"
            ):
                range_end = pattern[pos + 2]
                if char > range_end:
                    raise ValueError("invalid character range")
                ranges.append((char, range_end))
                pos += 3
            else:
                ranges.append((char, char))
                pos += 1

        raise ValueError("unclosed character class")

    # Parse the pattern into (atom, quantifier) tokens. Each atom consumes
    # exactly one character when it matches.
    pos = 0
    while pos < pattern_len:
        char = pattern[pos]

        if char in "*+?":
            raise ValueError("quantifier has no preceding element")

        if char == "[":
            atom, pos = parse_class(pos + 1)
        elif char == ".":
            atom = ("dot", None)
            pos += 1
        else:
            atom = ("literal", char)
            pos += 1

        quantifier = ""
        if pos < pattern_len and pattern[pos] in "*+?":
            quantifier = pattern[pos]
            pos += 1
            if pos < pattern_len and pattern[pos] in "*+?":
                raise ValueError("multiple quantifiers on one element")

        tokens.append((atom, quantifier))

    text_len = len(text)

    def atom_matches(atom, char):
        kind, value = atom

        if kind == "literal":
            return char == value
        if kind == "dot":
            return True

        negated, ranges = value
        contained = any(low <= char <= high for low, high in ranges)
        return not contained if negated else contained

    @lru_cache(maxsize=None)
    def search(token_index, text_index):
        if token_index == len(tokens):
            return text_index == text_len

        atom, quantifier = tokens[token_index]

        if quantifier == "":
            return (
                text_index < text_len
                and atom_matches(atom, text[text_index])
                and search(token_index + 1, text_index + 1)
            )

        if quantifier == "?":
            # Try the consuming branch first, then backtrack to zero uses.
            if (
                text_index < text_len
                and atom_matches(atom, text[text_index])
                and search(token_index + 1, text_index + 1)
            ):
                return True
            return search(token_index + 1, text_index)

        # For '*' and '+', collect every reachable repetition endpoint, then
        # backtrack from the greatest endpoint to the smallest permitted one.
        endpoints = [text_index]
        endpoint = text_index
        while endpoint < text_len and atom_matches(atom, text[endpoint]):
            endpoint += 1
            endpoints.append(endpoint)

        minimum = 1 if quantifier == "+" else 0
        for repetitions in range(len(endpoints) - 1, minimum - 1, -1):
            if search(token_index + 1, endpoints[repetitions]):
                return True
        return False

    return search(0, 0)
