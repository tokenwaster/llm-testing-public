def match(pattern: str, text: str) -> bool:
    atoms = []
    i = 0

    # Parse the whole pattern before matching so malformed patterns always raise.
    while i < len(pattern):
        char = pattern[i]
        if char in "*+?":
            raise ValueError("Quantifier without a preceding element")

        i += 1
        if char == "[":
            end = pattern.find("]", i)
            if end == -1:
                raise ValueError("Unclosed character class")

            negated = i < end and pattern[i] == "^"
            if negated:
                i += 1
            if i == end:
                raise ValueError("Empty character class")

            singles = set()
            ranges = []
            while i < end:
                if i + 2 < end and pattern[i + 1] == "-":
                    low, high = pattern[i], pattern[i + 2]
                    if low > high:
                        raise ValueError("Reversed character range")
                    ranges.append((low, high))
                    i += 3
                else:
                    singles.add(pattern[i])
                    i += 1
            i = end + 1

            def accepts(c, singles=singles, ranges=ranges, negated=negated):
                inside = c in singles or any(lo <= c <= hi for lo, hi in ranges)
                return inside != negated

        elif char == ".":
            def accepts(c):
                return True

        else:
            def accepts(c, literal=char):
                return c == literal

        quantifier = None
        if i < len(pattern) and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1
        atoms.append((accepts, quantifier))

    # Backtrack with an explicit stack to avoid Python's recursion limit.
    # The final flag records whether the current '+' has consumed a character.
    stack = [(0, 0, False)]
    seen = set()
    while stack:
        state = stack.pop()
        if state in seen:
            continue
        seen.add(state)
        atom, pos, consumed = state

        if atom == len(atoms):
            if pos == len(text):
                return True
            continue

        accepts, quantifier = atoms[atom]
        if quantifier in ("*", "?") or (quantifier == "+" and consumed):
            stack.append((atom + 1, pos, False))

        if pos < len(text) and accepts(text[pos]):
            if quantifier in ("*", "+"):
                stack.append((atom, pos + 1, quantifier == "+"))
            else:
                stack.append((atom + 1, pos + 1, False))

    return False
