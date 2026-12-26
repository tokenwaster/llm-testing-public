import sys
from typing import Callable


def _match_any(_ch: str) -> bool:
    return True


def _make_literal_matcher(expected: str) -> Callable[[str], bool]:
    def matcher(ch: str) -> bool:
        return ch == expected

    return matcher


def _make_class_matcher(
    singles: frozenset[str],
    ranges: tuple[tuple[str, str], ...],
    negated: bool,
) -> Callable[[str], bool]:
    def matcher(ch: str) -> bool:
        matched = ch in singles or any(lo <= ch <= hi for lo, hi in ranges)
        return not matched if negated else matched

    return matcher


def _parse(pattern: str) -> list[tuple[Callable[[str], bool], str | None]]:
    tokens: list[tuple[Callable[[str], bool], str | None]] = []
    i = 0
    n = len(pattern)

    while i < n:
        ch = pattern[i]
        if ch in ("*", "+", "?"):
            raise ValueError(f"Quantifier {ch!r} with nothing before it at index {i}")

        if ch == ".":
            pred = _match_any
            i += 1
        elif ch == "[":
            i += 1
            if i < n and pattern[i] == "^":
                negated = True
                i += 1
            else:
                negated = False

            if i >= n:
                raise ValueError("Unclosed character class '['")
            if pattern[i] == "]":
                raise ValueError("Empty character class")

            singles: set[str] = set()
            ranges: list[tuple[str, str]] = []

            while i < n and pattern[i] != "]":
                if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
                    lo = pattern[i]
                    hi = pattern[i + 2]
                    if lo > hi:
                        raise ValueError(f"Invalid character range {lo!r}-{hi!r}")
                    ranges.append((lo, hi))
                    i += 3
                else:
                    singles.add(pattern[i])
                    i += 1

            if i >= n or pattern[i] != "]":
                raise ValueError("Unclosed character class '['")
            i += 1  # consume closing ']'

            pred = _make_class_matcher(frozenset(singles), tuple(ranges), negated)
        else:
            pred = _make_literal_matcher(ch)
            i += 1

        quant: str | None = None
        if i < n and pattern[i] in ("*", "+", "?"):
            quant = pattern[i]
            i += 1

        tokens.append((pred, quant))

    return tokens


def match(pattern: str, text: str) -> bool:
    tokens = _parse(pattern)
    num_tokens = len(tokens)
    text_len = len(text)

    if num_tokens + 100 > sys.getrecursionlimit():
        sys.setrecursionlimit(num_tokens + 100)

    failed: set[tuple[int, int]] = set()

    def backtrack(tok_idx: int, txt_idx: int) -> bool:
        if tok_idx == num_tokens:
            return txt_idx == text_len

        state = (tok_idx, txt_idx)
        if state in failed:
            return False

        pred, quant = tokens[tok_idx]

        if quant is None:
            if txt_idx < text_len and pred(text[txt_idx]) and backtrack(tok_idx + 1, txt_idx + 1):
                return True
        elif quant == "?":
            if backtrack(tok_idx + 1, txt_idx):
                return True
            if txt_idx < text_len and pred(text[txt_idx]) and backtrack(tok_idx + 1, txt_idx + 1):
                return True
        elif quant == "*":
            if backtrack(tok_idx + 1, txt_idx):
                return True
            k = txt_idx
            while k < text_len and pred(text[k]):
                if backtrack(tok_idx + 1, k + 1):
                    return True
                k += 1
        elif quant == "+":
            k = txt_idx
            while k < text_len and pred(text[k]):
                if backtrack(tok_idx + 1, k + 1):
                    return True
                k += 1

        failed.add(state)
        return False

    return backtrack(0, 0)
