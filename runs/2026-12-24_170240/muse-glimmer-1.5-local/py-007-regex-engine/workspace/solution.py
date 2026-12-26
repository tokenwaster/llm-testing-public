from functools import lru_cache


def match(pattern: str, text: str) -> bool:
    # Parse pattern into elements: (kind, data, quantifier)
    # kind: 'lit', 'dot', or 'class'
    # quantifier: None, '*', '+', or '?'
    elements = []
    i = 0
    n = len(pattern)

    while i < n:
        c = pattern[i]

        if c in "*+?":
            raise ValueError("Quantifier with nothing before it")

        if c == ".":
            kind = "dot"
            data = None
            i += 1
        elif c == "[":
            i += 1
            negated = False
            if i < n and pattern[i] == "^":
                negated = True
                i += 1

            if i >= n:
                raise ValueError("Unclosed character class")
            if pattern[i] == "]":
                raise ValueError("Empty character class")

            chars = set()
            ranges = []

            while i < n and pattern[i] != "]":
                lo = pattern[i]
                i += 1
                if i < n and pattern[i] == "-" and i + 1 < n and pattern[i + 1] != "]":
                    hi = pattern[i + 1]
                    i += 2
                    if ord(lo) > ord(hi):
                        raise ValueError("Invalid range in character class")
                    ranges.append((lo, hi))
                else:
                    chars.add(lo)

            if i >= n:
                raise ValueError("Unclosed character class")

            i += 1  # consume ']'
            kind = "class"
            data = (negated, frozenset(chars), tuple(ranges))
        else:
            kind = "lit"
            data = c
            i += 1

        quant = None
        if i < n and pattern[i] in "*+?":
            quant = pattern[i]
            i += 1
            # A following quantifier will be caught at the top
            # of the loop as having nothing before it.

        elements.append((kind, data, quant))

    def _single_matches(kind, data, ch):
        if kind == "lit":
            return ch == data
        if kind == "dot":
            return True
        # character class
        negated, chars, ranges = data
        inside = ch in chars
        if not inside:
            for lo, hi in ranges:
                if lo <= ch <= hi:
                    inside = True
                    break
        return (not inside) if negated else inside

    @lru_cache(maxsize=None)
    def dfs(pi, ti):
        if pi == len(elements):
            return ti == len(text)

        kind, data, quant = elements[pi]

        if quant is None:
            if ti < len(text) and _single_matches(kind, data, text[ti]):
                return dfs(pi + 1, ti + 1)
            return False

        # Count how many consecutive characters match this element.
        max_count = 0
        while ti + max_count < len(text) and _single_matches(
            kind, data, text[ti + max_count]
        ):
            max_count += 1

        if quant == "?":
            min_count = 0
            max_count = min(max_count, 1)
        elif quant == "*":
            min_count = 0
        elif quant == "+":
            min_count = 1
        else:  # pragma: no cover - unreachable
            min_count = 1

        # Greedy backtracking: try longest match first, then shorter.
        for count in range(max_count, min_count - 1, -1):
            if dfs(pi + 1, ti + count):
                return True
        return False

    return dfs(0, 0)
