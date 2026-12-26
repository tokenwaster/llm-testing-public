def match(pattern: str, text: str) -> bool:
    tokens = []
    i = 0
    n = len(pattern)

    # Parse and validate the entire pattern before matching.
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
            element = ("class", (negated, ranges))
        elif ch == ".":
            element = ("any", None)
            i += 1
        else:
            element = ("literal", ch)
            i += 1

        quantifier = ""
        if i < n and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        tokens.append((element, quantifier))

    def matches_char(element, char):
        kind, value = element

        if kind == "any":
            return True
        if kind == "literal":
            return char == value

        negated, ranges = value
        contained = any(start <= char <= end for start, end in ranges)
        return not contained if negated else contained

    # Backtrack using an explicit stack to avoid recursion depth limits.
    # Each state is (token index, text index).
    stack = [(0, 0)]
    visited = set()

    while stack:
        p, t = stack.pop()

        if (p, t) in visited:
            continue
        visited.add((p, t))

        if p == len(tokens):
            if t == len(text):
                return True
            continue

        element, quantifier = tokens[p]
        can_consume = t < len(text) and matches_char(element, text[t])

        if quantifier == "*":
            # Skip the element or consume one character and repeat.
            stack.append((p + 1, t))
            if can_consume:
                stack.append((p, t + 1))

        elif quantifier == "+":
            # Consume at least one character, then advance or repeat.
            if can_consume:
                stack.append((p + 1, t + 1))
                stack.append((p, t + 1))

        elif quantifier == "?":
            # Skip the element or consume exactly one character.
            stack.append((p + 1, t))
            if can_consume:
                stack.append((p + 1, t + 1))

        elif can_consume:
            stack.append((p + 1, t + 1))

    return False
