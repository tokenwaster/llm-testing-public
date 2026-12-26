"""A hand-written JSON parser (no json / third-party libraries).

parse(text) -> the equivalent Python object, or None if `text` is not valid JSON.
"""

import re
import sys

__all__ = ["parse"]

# Allow very large integer literals (Python 3.11+ limits int<->str by default).
try:
    sys.set_int_max_str_digits(0)
except AttributeError:
    pass


class _Invalid(Exception):
    """Internal signal: the document is malformed."""


_MISSING = object()

_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}

_HEX = frozenset("0123456789abcdefABCDEF")
_WS = frozenset(" \t\n\r")
_DIGITS = frozenset("0123456789")

# Strict JSON number grammar.
_NUMBER_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")


def _hex4(s, i, n):
    """Read exactly four hex digits at s[i:i+4]; return their value."""
    if i + 4 > n:
        raise _Invalid
    a, b, c, d = s[i], s[i + 1], s[i + 2], s[i + 3]
    if a not in _HEX or b not in _HEX or c not in _HEX or d not in _HEX:
        raise _Invalid
    return int(s[i:i + 4], 16)


class _Parser:
    def __init__(self, s):
        self.s = s
        self.n = len(s)
        self.i = 0

    # ---- low level helpers -------------------------------------------------
    def ws(self):
        s, n, i = self.s, self.n, self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def peek(self):
        if self.i >= self.n:
            raise _Invalid
        return self.s[self.i]

    def expect(self, ch):
        if self.i >= self.n or self.s[self.i] != ch:
            raise _Invalid
        self.i += 1

    def literal(self, word, value):
        if not self.s.startswith(word, self.i):
            raise _Invalid
        self.i += len(word)
        return value

    # ---- strings -----------------------------------------------------------
    def string(self):
        """Parse a string; self.i must point at the opening quote."""
        s, n = self.s, self.n
        i = self.i + 1
        start = i
        parts = []
        while True:
            if i >= n:
                raise _Invalid                      # unterminated string
            c = s[i]
            if c == '"':
                parts.append(s[start:i])
                self.i = i + 1
                return "".join(parts)
            if c == "\\":
                parts.append(s[start:i])
                i += 1
                if i >= n:
                    raise _Invalid
                e = s[i]
                if e in _ESCAPES:
                    parts.append(_ESCAPES[e])
                    i += 1
                elif e == "u":
                    code = _hex4(s, i + 1, n)
                    i += 5
                    if 0xD800 <= code <= 0xDBFF:
                        # Try to combine with a following low surrogate.
                        if (i + 6 <= n and s[i] == "\\" and s[i + 1] == "u"):
                            low = _hex4(s, i + 2, n)
                            if 0xDC00 <= low <= 0xDFFF:
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                                i += 6
                    parts.append(chr(code))
                else:
                    raise _Invalid                  # unknown escape
                start = i
            elif c < " ":                           # raw control character
                raise _Invalid
            else:
                i += 1

    # ---- numbers -----------------------------------------------------------
    def number(self):
        m = _NUMBER_RE.match(self.s, self.i)
        if m is None:
            raise _Invalid
        tok = m.group(0)
        self.i = m.end()
        if "." in tok or "e" in tok or "E" in tok:
            return float(tok)
        return int(tok)

    # ---- values (iterative, so deep nesting is fine) -----------------------
    def document(self):
        s, n = self.s, self.n
        root = _MISSING
        stack = []                 # frames: [container, current_key]
        state = "value"

        while True:
            if state == "value":
                self.ws()
                c = self.peek()

                if c == "{" or c == "[":
                    if c == "{":
                        cont, close = {}, "}"
                    else:
                        cont, close = [], "]"

                    if not stack:
                        root = cont
                    else:
                        frame = stack[-1]
                        if isinstance(frame[0], dict):
                            frame[0][frame[1]] = cont
                        else:
                            frame[0].append(cont)

                    self.i += 1
                    stack.append([cont, None])
                    self.ws()
                    if self.peek() == close:        # empty container
                        self.i += 1
                        stack.pop()
                        state = "after"
                        continue
                    if c == "{":
                        self.expect('"')
                        key = self.string()
                        self.ws()
                        self.expect(":")
                        stack[-1][1] = key
                    continue                        # parse first value

                # scalar
                if c == '"':
                    val = self.string()
                elif c == "t":
                    val = self.literal("true", True)
                elif c == "f":
                    val = self.literal("false", False)
                elif c == "n":
                    val = self.literal("null", None)
                elif c == "-" or c in _DIGITS:
                    val = self.number()
                else:
                    raise _Invalid

                if not stack:
                    root = val
                else:
                    frame = stack[-1]
                    if isinstance(frame[0], dict):
                        frame[0][frame[1]] = val
                    else:
                        frame[0].append(val)
                state = "after"
                continue

            # state == "after": a value was just completed
            self.ws()
            if not stack:
                if self.i != n:
                    raise _Invalid                  # trailing garbage
                return root

            frame = stack[-1]
            c = self.peek()
            if isinstance(frame[0], dict):
                if c == "}":
                    self.i += 1
                    stack.pop()
                    continue
                if c == ",":
                    self.i += 1
                    self.ws()
                    self.expect('"')                # no trailing commas
                    key = self.string()
                    self.ws()
                    self.expect(":")
                    frame[1] = key
                    state = "value"
                    continue
                raise _Invalid
            else:
                if c == "]":
                    self.i += 1
                    stack.pop()
                    continue
                if c == ",":
                    self.i += 1                     # no trailing commas
                    state = "value"
                    continue
                raise _Invalid


def parse(text: str):
    """Parse a JSON document; return the Python object, or None if invalid."""
    if not isinstance(text, str):
        return None
    try:
        return _Parser(text).document()
    except _Invalid:
        return None
    except RecursionError:
        return None
