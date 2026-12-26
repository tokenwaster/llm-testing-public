from functools import lru_cache


def _parse_class(pattern, start):
    """Parse a character class beginning at pattern[start] == '['."""
    i = start + 1
    negated = False

    if i < len(pattern) and pattern[i] == "^":
        negated = True
        i += 1

    end = pattern.find("]", i)
    if end == -1:
        raise ValueError("unclosed character class")

    content = pattern[i:end]
    if not content:
        raise ValueError("empty character class")

    # Each range is stored as an inclusive pair of character code points.
    ranges = []
    k = 0
    while k < len(content):
        if k + 2 < len(content) and content[k + 1] == "-":
            low = ord(content[k])
            high = ord(content[k + 2])
            if low > high:
                raise ValueError("invalid character range")
            ranges.append((low, high))
            k += 3
        else:
            code = ord(content[k])
            ranges.append((code, code))
            k += 1

    return ("class", negated, ranges), end + 1


def _parse(pattern):
    tokens = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError("quantifier has no preceding element")

        if char == "[":
            atom, i = _parse_class(pattern, i)
        elif char == ".":
            atom = ("any",)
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


def _atom_matches(atom, char):
    kind = atom[0]

    if kind == "any":
        return True
    if kind == "literal":
        return char == atom[1]

    _, negated, ranges = atom
    code = ord(char)
    contained = any(low <= code <= high for low, high in ranges)
    return not contained if negated else contained


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    text_length = len(text)

    @lru_cache(maxsize=None)
    def search(token_index, text_index):
        if token_index == len(tokens):
            return text_index == text_length

        atom, quantifier = tokens[token_index]

        if not quantifier:
            return (
                text_index < text_length
                and _atom_matches(atom, text[text_index])
                and search(token_index + 1, text_index + 1)
            )

        if quantifier == "?":
            if search(token_index + 1, text_index):
                return True
            return (
                text_index < text_length
                and _atom_matches(atom, text[text_index])
                and search(token_index + 1, text_index + 1)
            )

        minimum = 1 if quantifier == "+" else 0
        end = text_index

        while end < text_length and _atom_matches(atom, text[end]):
            end += 1

        available = end - text_index
        if available < minimum:
            return False

        # Try longer matches first, backtracking as necessary.
        for count in range(available, minimum - 1, -1):
            if search(token_index + 1, text_index + count):
                return True

        return False

    return search(0, 0)
