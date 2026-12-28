from functools import lru_cache
import sys

_QUANTIFIERS = frozenset("*+?")


def _parse_class(pattern: str, start: int):
    n = len(pattern)
    i = start + 1
    negated = False

    if i < n and pattern[i] == "^":
        negated = True
        i += 1

    ranges = []
    first = True

    while i < n and pattern[i] != "]":
        ch = pattern[i]

        if ch == "-" and first:
            ranges.append((ord("-"), ord("-")))
            i += 1
        elif i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            lo = ord(ch)
            hi = ord(pattern[i + 2])
            if lo > hi:
                raise ValueError("invalid character range")
            ranges.append((lo, hi))
            i += 3
        else:
            ranges.append((ord(ch), ord(ch)))
            i += 1

        first = False

    if i >= n:
        raise ValueError("unclosed character class")
    if not ranges:
        raise ValueError("empty character class")

    return ("class", negated, tuple(ranges)), i + 1


def _parse(pattern: str):
    nodes = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]

        if ch in _QUANTIFIERS:
            raise ValueError("quantifier with nothing before it")

        if ch == ".":
            atom = ("dot",)
            i += 1
        elif ch == "[":
            atom, i = _parse_class(pattern, i)
        else:
            atom = ("literal", ch)
            i += 1

        if i < n and pattern[i] in _QUANTIFIERS:
            quant = pattern[i]
            i += 1

            if i < n and pattern[i] in _QUANTIFIERS:
                raise ValueError("nested quantifiers are not supported")

            if quant == "*":
                nodes.append((atom, "*"))
            elif quant == "?":
                nodes.append((atom, "?"))
            else:  # '+'
                nodes.append((atom, None))
                nodes.append((atom, "*"))
        else:
            nodes.append((atom, None))

    return nodes


def _atom_matches(atom, ch: str) -> bool:
    kind = atom[0]

    if kind == "dot":
        return True

    if kind == "literal":
        return ch == atom[1]

    _, negated, ranges = atom
    code = ord(ch)
    inside = any(lo <= code <= hi for lo, hi in ranges)
    return not inside if negated else inside


def match(pattern: str, text: str) -> bool:
    nodes = _parse(pattern)
    m = len(nodes)
    n = len(text)

    sys.setrecursionlimit(max(sys.getrecursionlimit(), m + n + 1000))

    @lru_cache(maxsize=None)
    def backtrack(node_index: int, text_index: int) -> bool:
        if node_index == m:
            return text_index == n

        atom, quant = nodes[node_index]

        if quant is None:
            return (
                text_index < n
                and _atom_matches(atom, text[text_index])
                and backtrack(node_index + 1, text_index + 1)
            )

        if quant == "?":
            if (
                text_index < n
                and _atom_matches(atom, text[text_index])
                and backtrack(node_index + 1, text_index + 1)
            ):
                return True
            return backtrack(node_index + 1, text_index)

        # quant == "*"
        if (
            text_index < n
            and _atom_matches(atom, text[text_index])
            and backtrack(node_index, text_index + 1)
        ):
            return True
        return backtrack(node_index + 1, text_index)

    return backtrack(0, 0)
