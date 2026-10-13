from functools import lru_cache


def match(pattern: str, text: str) -> bool:
    tokens = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError(f"Quantifier {char!r} has no preceding element")

        if char == "[":
            i += 1
            negated = i < len(pattern) and pattern[i] == "^"
            if negated:
                i += 1

            chars = []
            while i < len(pattern) and pattern[i] != "]":
                chars.append(pattern[i])
                i += 1

            if i == len(pattern):
                raise ValueError("Unclosed character class")
            if not chars:
                raise ValueError("Empty character class")

            singles = set()
            ranges = []
            j = 0
            while j < len(chars):
                if (
                    chars[j] != "-"
                    and j + 2 < len(chars)
                    and chars[j + 1] == "-"
                ):
                    start, end = chars[j], chars[j + 2]
                    if ord(start) > ord(end):
                        raise ValueError("Descending character range")
                    ranges.append((ord(start), ord(end)))
                    j += 3
                else:
                    singles.add(chars[j])
                    j += 1

            atom = ("class", frozenset(singles), tuple(ranges), negated)
            i += 1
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

    def matches_atom(atom, char):
        kind = atom[0]
        if kind == "any":
            return True
        if kind == "literal":
            return char == atom[1]

        _, singles, ranges, negated = atom
        found = char in singles or any(
            start <= ord(char) <= end for start, end in ranges
        )
        return not found if negated else found

    @lru_cache(maxsize=None)
    def visit(token_index, text_index):
        if token_index == len(tokens):
            return text_index == len(text)

        atom, quantifier = tokens[token_index]

        if quantifier == "?":
            if visit(token_index + 1, text_index):
                return True
            return (
                text_index < len(text)
                and matches_atom(atom, text[text_index])
                and visit(token_index + 1, text_index + 1)
            )

        if quantifier in ("*", "+"):
            end = text_index
            while end < len(text) and matches_atom(atom, text[end]):
                end += 1

            minimum = 1 if quantifier == "+" else 0
            for next_index in range(end, text_index + minimum - 1, -1):
                if visit(token_index + 1, next_index):
                    return True
            return False

        return (
            text_index < len(text)
            and matches_atom(atom, text[text_index])
            and visit(token_index + 1, text_index + 1)
        )

    return visit(0, 0)
