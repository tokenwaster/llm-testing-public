_QUANTIFIERS = frozenset({"*", "+", "?"})


def _parse_char_class(
    pattern: str, start: int
) -> tuple[tuple[bool, frozenset[str], tuple[tuple[str, str], ...]], int]:
    """Parse a character class starting at `start` (where pattern[start] == '[')."""
    n = len(pattern)
    i = start + 1
    if i >= n:
        raise ValueError("Unclosed character class '['")

    negated = False
    if pattern[i] == "^":
        negated = True
        i += 1
        if i >= n:
            raise ValueError("Unclosed character class '[^'")

    if pattern[i] == "]":
        raise ValueError("Empty character class")

    chars: set[str] = set()
    ranges: list[tuple[str, str]] = []

    while i < n and pattern[i] != "]":
        ch = pattern[i]
        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            end_ch = pattern[i + 2]
            if ord(ch) > ord(end_ch):
                raise ValueError(f"Invalid character range '{ch}-{end_ch}'")
            ranges.append((ch, end_ch))
            i += 3
        else:
            chars.add(ch)
            i += 1

    if i >= n:
        raise ValueError("Unclosed character class '['")

    return (negated, frozenset(chars), tuple(ranges)), i + 1


def _parse_pattern(pattern: str) -> list[tuple[tuple[str, object], str]]:
    """Parse `pattern` into a list of ((kind, data), quantifier) tokens."""
    tokens: list[tuple[tuple[str, object], str]] = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]
        if ch in _QUANTIFIERS:
            raise ValueError(f"Quantifier '{ch}' has nothing to repeat at index {i}")

        if ch == ".":
            matcher: tuple[str, object] = ("dot", None)
            i += 1
        elif ch == "[":
            cls, i = _parse_char_class(pattern, i)
            matcher = ("class", cls)
        else:
            matcher = ("literal", ch)
            i += 1

        quant = ""
        if i < n and pattern[i] in _QUANTIFIERS:
            quant = pattern[i]
            i += 1

        tokens.append((matcher, quant))

    return tokens


def _char_matches(matcher: tuple[str, object], ch: str) -> bool:
    """Return whether a single token matcher matches the character `ch`."""
    kind, data = matcher
    if kind == "literal":
        return ch == data
    if kind == "dot":
        return True
    negated, chars, ranges = data  # type: ignore[misc]
    found = ch in chars or any(lo <= ch <= hi for lo, hi in ranges)
    return not found if negated else found


def match(pattern: str, text: str) -> bool:
    """Return True if `pattern` matches the entire `text`, False otherwise."""
    tokens = _parse_pattern(pattern)
    num_tokens = len(tokens)

    def epsilon_closure(indices: set[int]) -> set[int]:
        result = set(indices)
        stack = list(indices)
        while stack:
            ti = stack.pop()
            if ti < num_tokens and tokens[ti][1] in ("*", "?"):
                nxt = ti + 1
                if nxt not in result:
                    result.add(nxt)
                    stack.append(nxt)
        return result

    states = epsilon_closure({0})

    for ch in text:
        if not states:
            return False
        next_states: set[int] = set()
        for ti in states:
            if ti >= num_tokens:
                continue
            matcher, quant = tokens[ti]
            if _char_matches(matcher, ch):
                if quant in ("*", "+"):
                    next_states.add(ti)
                next_states.add(ti + 1)
        states = epsilon_closure(next_states)

    return num_tokens in states
