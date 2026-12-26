def _parse(pattern):
    """Parse pattern into a list of (test, quantifier) pairs."""
    elements = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in "*+?":
            raise ValueError(f"nothing to repeat at position {i}")
        if c == "[":
            test, i = _parse_class(pattern, i)
        elif c == ".":
            test = (True, [])  # negated empty class: matches any character
            i += 1
        else:
            test = (False, [(c, c)])
            i += 1
        quant = ""
        if i < n and pattern[i] in "*+?":
            quant = pattern[i]
            i += 1
        elements.append((test, quant))
    return elements


def _parse_class(pattern, start):
    """Parse the class opening at start; return ((negated, ranges), next index)."""
    n = len(pattern)
    i = start + 1
    negated = False
    if i < n and pattern[i] == "^":
        negated = True
        i += 1
    ranges = []
    # A ']' in the first position is a literal, so classes are never empty.
    while i < n and (pattern[i] != "]" or not ranges):
        lo = pattern[i]
        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            hi = pattern[i + 2]
            if lo > hi:
                raise ValueError(f"bad character range {lo}-{hi}")
            ranges.append((lo, hi))
            i += 3
        else:
            ranges.append((lo, lo))
            i += 1
    if i >= n:
        raise ValueError(f"unclosed character class at position {start}")
    return (negated, ranges), i + 1


def _accepts(test, ch):
    negated, ranges = test
    return any(lo <= ch <= hi for lo, hi in ranges) != negated


def match(pattern: str, text: str) -> bool:
    """Return True if pattern matches the entire text.

    Tracks all reachable pattern positions at once, which is equivalent to
    backtracking but avoids exponential blowup and recursion limits.
    """
    elements = _parse(pattern)
    end = len(elements)

    def close(states):
        # Add positions reachable by skipping optional elements.
        result = set()
        for s in states:
            while s not in result:
                result.add(s)
                if s < end and elements[s][1] in ("*", "?"):
                    s += 1
        return result

    current = close({0})
    for ch in text:
        following = set()
        for s in current:
            if s < end:
                test, quant = elements[s]
                if _accepts(test, ch):
                    following.add(s + 1)
                    if quant in ("*", "+"):
                        following.add(s)
        if not following:
            return False
        current = close(following)
    return end in current
