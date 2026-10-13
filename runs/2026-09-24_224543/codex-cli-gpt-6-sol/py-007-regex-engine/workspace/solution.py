from functools import lru_cache


def match(pattern: str, text: str) -> bool:
    tokens = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError("quantifier has no preceding element")

        if char == "[":
            end = pattern.find("]", i + 1)
            if end == -1:
                raise ValueError("unclosed character class")

            contents = pattern[i + 1:end]
            negated = contents.startswith("^")
            if negated:
                contents = contents[1:]
            if not contents:
                raise ValueError("empty character class")

            ranges = []
            k = 0
            while k < len(contents):
                if k + 2 < len(contents) and contents[k + 1] == "-":
                    start, stop = contents[k], contents[k + 2]
                    if start > stop:
                        raise ValueError("reversed character range")
                    ranges.append((start, stop))
                    k += 3
                else:
                    ranges.append((contents[k], contents[k]))
                    k += 1

            atom = ("class", (ranges, negated))
            i = end + 1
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

    def accepts(atom, char):
        kind, value = atom
        if kind == "dot":
            return True
        if kind == "literal":
            return char == value

        ranges, negated = value
        contained = any(start <= char <= stop for start, stop in ranges)
        return not contained if negated else contained

    @lru_cache(maxsize=None)
    def matches(token_index, text_index):
        if token_index == len(tokens):
            return text_index == len(text)

        atom, quantifier = tokens[token_index]
        consumes = (
            text_index < len(text)
            and accepts(atom, text[text_index])
        )

        if quantifier == "":
            return consumes and matches(token_index + 1, text_index + 1)
        if quantifier == "?":
            return (
                matches(token_index + 1, text_index)
                or (consumes and matches(token_index + 1, text_index + 1))
            )
        if quantifier == "*":
            return (
                matches(token_index + 1, text_index)
                or (consumes and matches(token_index, text_index + 1))
            )
        return consumes and (
            matches(token_index + 1, text_index + 1)
            or matches(token_index, text_index + 1)
        )

    return matches(0, 0)
