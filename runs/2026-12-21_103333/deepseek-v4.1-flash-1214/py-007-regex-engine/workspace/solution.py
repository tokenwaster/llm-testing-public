def _parse_class(pattern: str, start: int):
    """Parse a character class starting at pattern[start] == '['."""
    i = start + 1
    n = len(pattern)
    negated = False

    if i < n and pattern[i] == '^':
        negated = True
        i += 1

    if i >= n:
        raise ValueError("Unclosed character class")

    ranges = []

    # A ']' immediately after '[' or '[^' is treated as a literal.
    if pattern[i] == ']':
        ranges.append((']', ']'))
        i += 1

    while i < n and pattern[i] != ']':
        first = pattern[i]
        i += 1

        if (
            i < n
            and pattern[i] == '-'
            and i + 1 < n
            and pattern[i + 1] != ']'
        ):
            last = pattern[i + 1]
            i += 2
            if ord(first) > ord(last):
                raise ValueError("Invalid character range")
            ranges.append((first, last))
        else:
            ranges.append((first, first))

    if i >= n or pattern[i] != ']':
        raise ValueError("Unclosed character class")

    i += 1
    return ("class", negated, tuple(ranges)), i


def _parse(pattern: str):
    tokens = []
    i = 0
    n = len(pattern)

    while i < n:
        c = pattern[i]

        if c in "*+?":
            raise ValueError("Quantifier has nothing to repeat")

        if c == '[':
            atom, i = _parse_class(pattern, i)
        elif c == '.':
            atom = ("dot",)
            i += 1
        else:
            atom = ("literal", c)
            i += 1

        quantifier = None
        if i < n and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        tokens.append((atom, quantifier))

    return tokens


def _matches(atom, ch: str) -> bool:
    kind = atom[0]

    if kind == "dot":
        return True

    if kind == "literal":
        return ch == atom[1]

    negated = atom[1]
    ranges = atom[2]

    found = False
    for low, high in ranges:
        if low <= ch <= high:
            found = True
            break

    return not found if negated else found


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    text_len = len(text)

    # positions contains all text indices reachable after the tokens
    # processed so far.
    positions = {0}

    for atom, quantifier in tokens:
        new_positions = set()

        if quantifier is None:
            for pos in positions:
                if pos < text_len and _matches(atom, text[pos]):
                    new_positions.add(pos + 1)

        elif quantifier == '?':
            new_positions.update(positions)
            for pos in positions:
                if pos < text_len and _matches(atom, text[pos]):
                    new_positions.add(pos + 1)

        elif quantifier == '*':
            new_positions.update(positions)
            queue = list(positions)
            head = 0

            while head < len(queue):
                pos = queue[head]
                head += 1

                if pos < text_len and _matches(atom, text[pos]):
                    nxt = pos + 1
                    if nxt not in new_positions:
                        new_positions.add(nxt)
                        queue.append(nxt)

        else:  # quantifier == '+'
            queue = []
            for pos in positions:
                if pos < text_len and _matches(atom, text[pos]):
                    nxt = pos + 1
                    if nxt not in new_positions:
                        new_positions.add(nxt)
                        queue.append(nxt)

            head = 0
            while head < len(queue):
                pos = queue[head]
                head += 1

                if pos < text_len and _matches(atom, text[pos]):
                    nxt = pos + 1
                    if nxt not in new_positions:
                        new_positions.add(nxt)
                        queue.append(nxt)

        positions = new_positions
        if not positions:
            return False

    return text_len in positions
