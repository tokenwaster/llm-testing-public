def match(pattern: str, text: str) -> bool:
    tokens = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]

        if ch in "*+?":
            raise ValueError("Quantifier without a preceding element")

        if ch == "[":
            i += 1
            negated = i < n and pattern[i] == "^"
            if negated:
                i += 1

            ranges = []
            while i < n and pattern[i] != "]":
                start = pattern[i]
                i += 1

                if i + 1 < n and pattern[i] == "-" and pattern[i + 1] != "]":
                    end = pattern[i + 1]
                    if start > end:
                        raise ValueError("Invalid character range")
                    ranges.append((start, end))
                    i += 2
                else:
                    ranges.append((start, start))

            if i >= n:
                raise ValueError("Unclosed character class")
            if not ranges:
                raise ValueError("Empty character class")

            i += 1
            element = ("class", negated, ranges)
        elif ch == ".":
            element = ("any",)
            i += 1
        else:
            element = ("literal", ch)
            i += 1

        quantifier = ""
        if i < n and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        tokens.append((element, quantifier))

    def matches_element(element, char):
        if element[0] == "any":
            return True
        if element[0] == "literal":
            return char == element[1]

        _, negated, ranges = element
        contained = any(start <= char <= end for start, end in ranges)
        return contained != negated

    m = len(text)
    previous = [False] * (m + 1)
    previous[0] = True

    for element, quantifier in tokens:
        current = [False] * (m + 1)

        if quantifier in ("*", "?"):
            current[0] = previous[0]

        for j in range(1, m + 1):
            accepts = matches_element(element, text[j - 1])

            if quantifier == "*":
                current[j] = previous[j] or (accepts and current[j - 1])
            elif quantifier == "+":
                current[j] = accepts and (previous[j - 1] or current[j - 1])
            elif quantifier == "?":
                current[j] = previous[j] or (accepts and previous[j - 1])
            else:
                current[j] = accepts and previous[j - 1]

        previous = current

    return previous[m]
