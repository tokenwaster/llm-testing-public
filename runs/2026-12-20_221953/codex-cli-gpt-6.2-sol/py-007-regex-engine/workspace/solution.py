def match(pattern: str, text: str) -> bool:
    tokens = []
    index = 0

    while index < len(pattern):
        char = pattern[index]
        index += 1
        negated = False
        intervals = []

        if char in "*+?":
            raise ValueError("Quantifier has no preceding element")

        if char == "[":
            end = pattern.find("]", index)
            if end == -1:
                raise ValueError("Unclosed character class")

            negated = pattern[index] == "^"
            if negated:
                index += 1
            if index == end:
                raise ValueError("Empty character class")

            while index < end:
                first = pattern[index]
                if index + 2 < end and pattern[index + 1] == "-":
                    last = pattern[index + 2]
                    if first > last:
                        raise ValueError("Reversed character range")
                    index += 3
                else:
                    last = first
                    index += 1
                intervals.append((first, last))

            index = end + 1
        elif char != ".":
            intervals.append((char, char))

        quantifier = None
        if index < len(pattern) and pattern[index] in "*+?":
            quantifier = pattern[index]
            index += 1

        tokens.append((intervals, negated, quantifier))

    # Backtrack with an explicit stack so long inputs do not hit recursion limits.
    pending = [(0, 0)]
    visited = set()

    while pending:
        token_index, text_index = pending.pop()
        state = (token_index, text_index)
        if state in visited:
            continue
        visited.add(state)

        if token_index == len(tokens):
            if text_index == len(text):
                return True
            continue

        intervals, negated, quantifier = tokens[token_index]

        if quantifier in ("*", "?"):
            pending.append((token_index + 1, text_index))

        if text_index == len(text):
            continue

        char = text[text_index]
        if intervals:
            in_set = any(first <= char <= last for first, last in intervals)
            if in_set == negated:
                continue

        if quantifier != "*":
            pending.append((token_index + 1, text_index + 1))
        if quantifier in ("*", "+"):
            pending.append((token_index, text_index + 1))

    return False
