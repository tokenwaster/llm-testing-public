def match(pattern: str, text: str) -> bool:
    elements = []
    i = 0

    while i < len(pattern):
        char = pattern[i]

        if char in "*+?":
            raise ValueError("Quantifier without a preceding element")

        if char == "[":
            i += 1
            negated = i < len(pattern) and pattern[i] == "^"
            if negated:
                i += 1

            items = []
            while i < len(pattern) and pattern[i] != "]":
                start = pattern[i]
                i += 1
                if i < len(pattern) and pattern[i] == "-":
                    if i + 1 >= len(pattern) or pattern[i + 1] == "]":
                        raise ValueError("Invalid character range")
                    end = pattern[i + 1]
                    if start > end:
                        raise ValueError("Invalid character range")
                    items.append((start, end))
                    i += 2
                else:
                    items.append((start, start))

            if i >= len(pattern):
                raise ValueError("Unclosed character class")
            if not items:
                raise ValueError("Empty character class")
            i += 1
            element = ("class", negated, items)
        elif char == "]":
            raise ValueError("Unmatched closing bracket")
        elif char == ".":
            element = ("any",)
            i += 1
        else:
            element = ("literal", char)
            i += 1

        quantifier = ""
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        elements.append((element, quantifier))

    def accepts(element, char):
        if element[0] == "any":
            return True
        if element[0] == "literal":
            return element[1] == char
        included = any(start <= char <= end for start, end in element[2])
        return not included if element[1] else included

    # Work backwards over pattern elements. Each row records whether the
    # remaining pattern matches the text starting at a given position.
    next_row = [False] * (len(text) + 1)
    next_row[len(text)] = True

    for element, quantifier in reversed(elements):
        row = [False] * (len(text) + 1)
        for pos in range(len(text), -1, -1):
            matches = pos < len(text) and accepts(element, text[pos])
            if quantifier == "*":
                row[pos] = next_row[pos] or (matches and row[pos + 1])
            elif quantifier == "+":
                row[pos] = matches and (next_row[pos + 1] or row[pos + 1])
            elif quantifier == "?":
                row[pos] = next_row[pos] or (matches and next_row[pos + 1])
            else:
                row[pos] = matches and next_row[pos + 1]
        next_row = row

    return next_row[0]
