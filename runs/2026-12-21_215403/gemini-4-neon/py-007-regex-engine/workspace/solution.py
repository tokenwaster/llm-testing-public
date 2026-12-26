from __future__ import annotations

_QUANTIFIERS = frozenset({"*", "+", "?"})


class _Atom:
    def matches(self, ch: str) -> bool:
        raise NotImplementedError


class _Literal(_Atom):
    __slots__ = ("char",)

    def __init__(self, char: str) -> None:
        self.char = char

    def matches(self, ch: str) -> bool:
        return ch == self.char


class _Any(_Atom):
    __slots__ = ()

    def matches(self, ch: str) -> bool:
        return True


class _CharClass(_Atom):
    __slots__ = ("chars", "ranges", "negated")

    def __init__(
        self,
        chars: frozenset[str],
        ranges: tuple[tuple[int, int], ...],
        negated: bool,
    ) -> None:
        self.chars = chars
        self.ranges = ranges
        self.negated = negated

    def matches(self, ch: str) -> bool:
        matched = ch in self.chars
        if not matched and self.ranges:
            code = ord(ch)
            for low, high in self.ranges:
                if low <= code <= high:
                    matched = True
                    break
        return not matched if self.negated else matched


def _parse_char_class(pattern: str, start: int) -> tuple[_CharClass, int]:
    i = start + 1
    n = len(pattern)
    if i >= n:
        raise ValueError(f"Unclosed character class at index {start}")

    negated = False
    if pattern[i] == "^":
        negated = True
        i += 1

    chars: set[str] = set()
    ranges: list[tuple[int, int]] = []
    first = True

    while i < n:
        if pattern[i] == "]" and not first:
            return _CharClass(frozenset(chars), tuple(ranges), negated), i + 1
        first = False
        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            low = ord(pattern[i])
            high = ord(pattern[i + 2])
            if low > high:
                raise ValueError(
                    f"Invalid character range '{pattern[i]}-{pattern[i + 2]}' at index {i}"
                )
            ranges.append((low, high))
            i += 3
        else:
            chars.add(pattern[i])
            i += 1

    raise ValueError(f"Unclosed character class at index {start}")


def _parse(pattern: str) -> list[tuple[_Atom, str]]:
    tokens: list[tuple[_Atom, str]] = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]
        if ch in _QUANTIFIERS:
            raise ValueError(f"Nothing to repeat for quantifier '{ch}' at index {i}")

        if ch == ".":
            atom: _Atom = _Any()
            i += 1
        elif ch == "[":
            atom, i = _parse_char_class(pattern, i)
        else:
            atom = _Literal(ch)
            i += 1

        quant = ""
        if i < n and pattern[i] in _QUANTIFIERS:
            quant = pattern[i]
            i += 1
            if i < n and pattern[i] in _QUANTIFIERS:
                raise ValueError(
                    f"Multiple quantifiers '{quant}{pattern[i]}' at index {i - 1}"
                )

        tokens.append((atom, quant))

    return tokens


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    m = len(text)

    next_row = [False] * (m + 1)
    next_row[m] = True

    for pi in range(len(tokens) - 1, -1, -1):
        atom, quant = tokens[pi]
        curr_row = [False] * (m + 1)

        if quant == "":
            for ti in range(m - 1, -1, -1):
                if next_row[ti + 1] and atom.matches(text[ti]):
                    curr_row[ti] = True
        elif quant == "?":
            curr_row[m] = next_row[m]
            for ti in range(m - 1, -1, -1):
                if next_row[ti] or (next_row[ti + 1] and atom.matches(text[ti])):
                    curr_row[ti] = True
        elif quant == "*":
            curr_row[m] = next_row[m]
            for ti in range(m - 1, -1, -1):
                if next_row[ti] or (curr_row[ti + 1] and atom.matches(text[ti])):
                    curr_row[ti] = True
        elif quant == "+":
            for ti in range(m - 1, -1, -1):
                if (next_row[ti + 1] or curr_row[ti + 1]) and atom.matches(text[ti]):
                    curr_row[ti] = True

        next_row = curr_row

    return next_row[0]
