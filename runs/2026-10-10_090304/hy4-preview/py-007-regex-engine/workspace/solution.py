def _parse_class(pattern: str, start: int):
    n = len(pattern)
    i = start + 1

    negated = False
    if i < n and pattern[i] == "^":
        negated = True
        i += 1

    items = []

    # Allow a leading ']' as a literal, as in "[]]".
    if i < n and pattern[i] == "]":
        items.append(("char", "]"))
        i += 1

    while i < n and pattern[i] != "]":
        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            lo = pattern[i]
            hi = pattern[i + 2]
            if ord(hi) < ord(lo):
                raise ValueError("invalid character range")
            items.append(("range", lo, hi))
            i += 3
        else:
            items.append(("char", pattern[i]))
            i += 1

    if i >= n or pattern[i] != "]":
        raise ValueError("unclosed character class")

    if not items:
        raise ValueError("empty character class")

    return ("class", negated, tuple(items)), i + 1


def _parse(pattern: str):
    nodes = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]

        if ch in "*+?":
            raise ValueError("quantifier with nothing to repeat")

        if ch == "[":
            atom, i = _parse_class(pattern, i)
        elif ch == ".":
            atom = ("dot",)
            i += 1
        else:
            atom = ("char", ch)
            i += 1

        quantifier = None
        if i < n and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        nodes.append((atom, quantifier))

    return nodes


def _atom_matches(atom, ch: str) -> bool:
    kind = atom[0]

    if kind == "dot":
        return True

    if kind == "char":
        return ch == atom[1]

    _, negated, items = atom
    inside = False

    for item in items:
        if item[0] == "char":
            if ch == item[1]:
                inside = True
                break
        else:
            lo, hi = item[1], item[2]
            if ord(lo) <= ord(ch) <= ord(hi):
                inside = True
                break

    return inside != negated


def match(pattern: str, text: str) -> bool:
    nodes = _parse(pattern)
    memo = {}

    def match_from(text_i: int, node_i: int) -> bool:
        if node_i == len(nodes):
            return text_i == len(text)

        key = (text_i, node_i)
        if key in memo:
            return memo[key]

        atom, quantifier = nodes[node_i]
        result = False

        if quantifier is None:
            result = (
                text_i < len(text)
                and _atom_matches(atom, text[text_i])
                and match_from(text_i + 1, node_i + 1)
            )

        elif quantifier == "?":
            if (
                text_i < len(text)
                and _atom_matches(atom, text[text_i])
                and match_from(text_i + 1, node_i + 1)
            ):
                result = True
            else:
                result = match_from(text_i, node_i + 1)

        elif quantifier == "*":
            starts = [text_i]
            j = text_i
            while j < len(text) and _atom_matches(atom, text[j]):
                j += 1
                starts.append(j)

            for start in reversed(starts):
                if match_from(start, node_i + 1):
                    result = True
                    break

        else:  # quantifier == "+"
            starts = []
            j = text_i
            while j < len(text) and _atom_matches(atom, text[j]):
                j += 1
                starts.append(j)

            for start in reversed(starts):
                if match_from(start, node_i + 1):
                    result = True
                    break

        memo[key] = result
        return result

    return match_from(0, 0)
