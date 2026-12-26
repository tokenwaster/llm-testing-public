def match(pattern: str, text: str) -> bool:
    def parse_class(i):
        negated = i < len(pattern) and pattern[i] == "^"
        if negated:
            i += 1

        end = pattern.find("]", i)
        if end == -1:
            raise ValueError("unclosed character class")
        if i == end:
            raise ValueError("empty character class")

        ranges = []
        while i < end:
            low = high = pattern[i]
            i += 1
            if i + 1 < end and pattern[i] == "-":
                high = pattern[i + 1]
                if high < low:
                    raise ValueError("descending character range")
                i += 2
            ranges.append((low, high))

        def accepts(char):
            return any(low <= char <= high for low, high in ranges) != negated

        return accepts, end + 1

    tokens = []
    i = 0
    while i < len(pattern):
        element = pattern[i]
        i += 1
        if element in "*+?":
            raise ValueError("quantifier without a preceding element")
        if element == "[":
            accepts, i = parse_class(i)
        elif element == ".":
            accepts = lambda char: True
        else:
            accepts = element.__eq__

        quantifier = ""
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1
        tokens.append((accepts, quantifier))

    # reachable[j] means the processed pattern matches text[:j].
    reachable = [True] + [False] * len(text)
    for accepts, quantifier in tokens:
        optional = quantifier in ("*", "?")
        repeats = quantifier in ("*", "+")
        following = [False] * len(reachable)
        following[0] = optional and reachable[0]
        for j, char in enumerate(text, 1):
            can_consume = reachable[j - 1] or (repeats and following[j - 1])
            following[j] = (optional and reachable[j]) or (
                can_consume and accepts(char)
            )
        reachable = following

    return reachable[-1]
