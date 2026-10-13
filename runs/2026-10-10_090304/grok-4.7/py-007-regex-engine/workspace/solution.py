def match(pattern: str, text: str) -> bool:
    """Return True if pattern matches the entire text.

    Supports literals, '.', '*', '+', '?', and character classes
    (including ranges and negation). Does not use the re module.
    Malformed patterns raise ValueError.
    """
    elements = _compile(pattern)
    memo = {}

    def matches(kind, payload, index):
        if index >= len(text):
            return False
        ch = text[index]
        if kind == "dot":
            return True
        if kind == "lit":
            return ch == payload
        negated, chars = payload
        present = ch in chars
        return (not present) if negated else present

    def search(ei, ti):
        key = (ei, ti)
        if key in memo:
            return memo[key]
        if ei == len(elements):
            ok = ti == len(text)
        else:
            kind, payload, quant = elements[ei]
            if quant == "one":
                ok = matches(kind, payload, ti) and search(ei + 1, ti + 1)
            elif quant == "opt":
                ok = (
                    matches(kind, payload, ti) and search(ei + 1, ti + 1)
                ) or search(ei + 1, ti)
            else:
                # zero or more: try every feasible consumption length
                ok = False
                pos = ti
                while True:
                    if search(ei + 1, pos):
                        ok = True
                        break
                    if not matches(kind, payload, pos):
                        break
                    pos += 1
        memo[key] = ok
        return ok

    return search(0, 0)


def _compile(pattern):
    elements = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in "*+?":
            if not elements or elements[-1][2] != "one":
                raise ValueError("malformed pattern")
            kind, payload, _quant = elements[-1]
            if c == "+":
                # one-or-more == exactly one, then zero-or-more
                elements.append((kind, payload, "star"))
            elif c == "*":
                elements[-1] = (kind, payload, "star")
            else:
                elements[-1] = (kind, payload, "opt")
            i += 1
            continue
        if c == "[":
            payload, i = _parse_class(pattern, i)
            elements.append(("class", payload, "one"))
            continue
        if c == ".":
            elements.append(("dot", None, "one"))
        else:
            elements.append(("lit", c, "one"))
        i += 1
    return elements


def _parse_class(pattern, i):
    """Parse a class starting at '['. Return ((negated, frozenset), new_index)."""
    n = len(pattern)
    i += 1
    if i >= n:
        raise ValueError("malformed pattern")
    negated = False
    if pattern[i] == "^":
        negated = True
        i += 1
        if i >= n:
            raise ValueError("malformed pattern")
    chars = set()
    first = True
    while i < n:
        c = pattern[i]
        # A ']' right after '[' or '[^' is a literal member, not the closer.
        if c == "]" and not first:
            return (negated, frozenset(chars)), i + 1
        if (
            c != "-"
            and i + 2 < n
            and pattern[i + 1] == "-"
            and pattern[i + 2] != "]"
        ):
            start = ord(c)
            end = ord(pattern[i + 2])
            if start > end:
                raise ValueError("malformed pattern")
            for code in range(start, end + 1):
                chars.add(chr(code))
            i += 3
            first = False
            continue
        chars.add(c)
        i += 1
        first = False
    raise ValueError("malformed pattern")
