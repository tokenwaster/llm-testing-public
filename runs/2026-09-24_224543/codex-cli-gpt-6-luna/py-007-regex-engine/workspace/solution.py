from functools import lru_cache


def match(pattern: str, text: str) -> bool:
    tokens = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError(f"Quantifier {char!r} has no preceding element")

        if char == "[":
            end = pattern.find("]", i + 1)
            if end == -1:
                raise ValueError("Unclosed character class")

            contents = pattern[i + 1:end]
            negated = contents.startswith("^")
            if negated:
                contents = contents[1:]
            if not contents:
                raise ValueError("Empty character class")

            chars = set()
            j = 0
            while j < len(contents):
                if j + 1 < len(contents) and contents[j + 1] == "-":
                    if j + 2 >= len(contents):
                        raise ValueError("Incomplete range in character class")
                    start, finish = contents[j], contents[j + 2]
                    if start > finish:
                        raise ValueError("Descending range in character class")
                    chars.update(chr(code) for code in range(ord(start), ord(finish) + 1))
                    j += 3
                else:
                    chars.add(contents[j])
                    j += 1

            predicate = (lambda c, chars=chars, negated=negated:
                         (c not in chars) if negated else (c in chars))
            i = end + 1
        elif char == ".":
            predicate = lambda c: True
            i += 1
        else:
            predicate = lambda c, literal=char: c == literal
            i += 1

        quantifier = ""
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1
            if i < len(pattern) and pattern[i] in "*+?":
                raise ValueError("Repeated quantifier")

        tokens.append((predicate, quantifier))

    @lru_cache(None)
    def visit(token_index: int, text_index: int) -> bool:
        if token_index == len(tokens):
            return text_index == len(text)

        predicate, quantifier = tokens[token_index]

        if quantifier == "":
            return (
                text_index < len(text)
                and predicate(text[text_index])
                and visit(token_index + 1, text_index + 1)
            )

        count = 0
        while text_index + count < len(text) and predicate(text[text_index + count]):
            count += 1

        minimum = 1 if quantifier == "+" else 0
        maximum = 1 if quantifier == "?" else count
        if quantifier == "+":
            maximum = count

        for consumed in range(minimum, maximum + 1):
            if visit(token_index + 1, text_index + consumed):
                return True
        return False

    return visit(0, 0)
