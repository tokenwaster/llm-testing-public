from functools import lru_cache


def match(pattern: str, text: str) -> bool:
    """Match the entire text using the supported regex subset."""
    tokens = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError("Quantifier has no preceding element")

        if char == "[":
            i += 1
            negated = i < len(pattern) and pattern[i] == "^"
            if negated:
                i += 1

            start = i
            while i < len(pattern) and pattern[i] != "]":
                i += 1

            if i == len(pattern):
                raise ValueError("Unclosed character class")
            if i == start:
                raise ValueError("Empty character class")

            members = pattern[start:i]
            ranges = []
            j = 0
            while j < len(members):
                if j + 2 < len(members) and members[j + 1] == "-":
                    low, high = members[j], members[j + 2]
                    if low > high:
                        raise ValueError("Descending character range")
                    ranges.append((low, high))
                    j += 3
                else:
                    ranges.append((members[j], members[j]))
                    j += 1

            atom = ("class", negated, tuple(ranges))
            i += 1
        else:
            atom = ("any",) if char == "." else ("literal", char)
            i += 1

        quantifier = ""
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        tokens.append((atom, quantifier))

    def accepts(atom, char):
        if atom[0] == "any":
            return True
        if atom[0] == "literal":
            return char == atom[1]

        contained = any(low <= char <= high for low, high in atom[2])
        return not contained if atom[1] else contained

    @lru_cache(maxsize=None)
    def backtrack(token_index, text_index):
        if token_index == len(tokens):
            return text_index == len(text)

        atom, quantifier = tokens[token_index]

        if quantifier == "":
            return (
                text_index < len(text)
                and accepts(atom, text[text_index])
                and backtrack(token_index + 1, text_index + 1)
            )

        if quantifier == "?":
            if (
                text_index < len(text)
                and accepts(atom, text[text_index])
                and backtrack(token_index + 1, text_index + 1)
            ):
                return True
            return backtrack(token_index + 1, text_index)

        end = text_index
        while end < len(text) and accepts(atom, text[end]):
            end += 1

        minimum = text_index + (1 if quantifier == "+" else 0)
        for next_index in range(end, minimum - 1, -1):
            if backtrack(token_index + 1, next_index):
                return True
        return False

    return backtrack(0, 0)
