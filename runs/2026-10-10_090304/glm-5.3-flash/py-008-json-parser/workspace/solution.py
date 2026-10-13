"""A strict JSON parser written from scratch (the `json` module is not used).

`parse(text)` returns the Python equivalent of the JSON document (dict, list,
str, int, float, True, False, None) or None when the input is not valid JSON.

The implementation is an iterative state machine (explicit stack instead of
recursion), so arbitrarily deeply nested documents are handled fine.
"""

_MISSING = object()  # sentinel meaning "no completed value is waiting"


class _ParseError(Exception):
    """Internal: raised whenever malformed input is detected."""


# ---------------------------------------------------------------------------
# Lexical helpers
# ---------------------------------------------------------------------------

_WHITESPACE = " \t\n\r"  # the only whitespace characters JSON allows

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


def _skip_ws(s, i, n):
    while i < n and s[i] in _WHITESPACE:
        i += 1
    return i


def _hex4(s, i):
    """Read exactly four hex digits at s[i:i + 4] -> (value, index_after)."""
    if i + 4 > len(s):
        raise _ParseError
    value = 0
    for k in range(i, i + 4):
        o = ord(s[k])
        if 48 <= o <= 57:        # '0'..'9'
            value = value * 16 + (o - 48)
        elif 65 <= o <= 70:      # 'A'..'F'
            value = value * 16 + (o - 55)
        elif 97 <= o <= 102:     # 'a'..'f'
            value = value * 16 + (o - 87)
        else:
            raise _ParseError
    return value, i + 4


def _parse_string(s, i):
    """Parse the string starting at s[i] == '"' -> (value, index_after)."""
    n = len(s)
    i += 1
    parts = []
    while True:
        if i >= n:
            raise _ParseError            # unterminated string
        c = s[i]
        if c == '"':
            return "".join(parts), i + 1
        if c == "\\":
            if i + 1 >= n:
                raise _ParseError
            esc = s[i + 1]
            if esc in _ESCAPES:
                parts.append(_ESCAPES[esc])
                i += 2
            elif esc == "u":
                cp, i = _hex4(s, i + 2)
                # Combine a UTF-16 surrogate pair when one follows.
                if (0xD800 <= cp <= 0xDBFF and i + 1 < n
                        and s[i] == "\\" and s[i + 1] == "u"):
                    low, after = _hex4(s, i + 2)
                    if 0xDC00 <= low <= 0xDFFF:
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)
                        i = after
                parts.append(chr(cp))
            else:
                raise _ParseError        # invalid escape character
        else:
            if ord(c) < 0x20:            # unescaped control character
                raise _ParseError
            parts.append(c)
            i += 1


def _parse_number(s, i):
    """Parse the number starting at s[i] ('-' or digit) -> (value, index_after)."""
    n = len(s)
    start = i
    if s[i] == "-":
        i += 1
    if i >= n:
        raise _ParseError
    c = s[i]
    if c == "0":                         # no leading zeros allowed
        i += 1
    elif "1" <= c <= "9":
        i += 1
        while i < n and "0" <= s[i] <= "9":
            i += 1
    else:
        raise _ParseError

    is_float = False
    if i < n and s[i] == ".":            # fraction
        i += 1
        if i >= n or not ("0" <= s[i] <= "9"):
            raise _ParseError
        while i < n and "0" <= s[i] <= "9":
            i += 1
        is_float = True
    if i < n and (s[i] == "e" or s[i] == "E"):  # exponent
        i += 1
        if i < n and (s[i] == "+" or s[i] == "-"):
            i += 1
        if i >= n or not ("0" <= s[i] <= "9"):
            raise _ParseError
        while i < n and "0" <= s[i] <= "9":
            i += 1
        is_float = True

    token = s[start:i]
    if is_float:
        return float(token), i
    return int(token), i


def _value_at(s, i):
    """Classify the token starting at s[i] (no whitespace skipping).

    Returns ("atom", value, index_after), ("array", None, index_after) or
    ("object", None, index_after); raises _ParseError for anything else.
    """
    c = s[i]
    if c == '"':
        value, j = _parse_string(s, i)
        return "atom", value, j
    if c == "-" or "0" <= c <= "9":
        value, j = _parse_number(s, i)
        return "atom", value, j
    if c == "t" and s.startswith("true", i):
        return "atom", True, i + 4
    if c == "f" and s.startswith("false", i):
        return "atom", False, i + 5
    if c == "n" and s.startswith("null", i):
        return "atom", None, i + 4
    if c == "[":
        return "array", None, i + 1
    if c == "{":
        return "object", None, i + 1
    raise _ParseError


# ---------------------------------------------------------------------------
# Iterative document parser (explicit stack instead of recursion)
# ---------------------------------------------------------------------------

# Array frame states
_A_OPEN = 0          # expecting the first value or ']'
_A_AFTER_VALUE = 1   # expecting ',' or ']'
_A_AFTER_COMMA = 2   # expecting a value (a ']' here is a trailing comma)

# Object frame states
_O_OPEN = 0          # expecting the first key or '}'
_O_AFTER_KEY = 1     # expecting ':'
_O_EXPECT_VALUE = 2  # expecting a value
_O_AFTER_VALUE = 3   # expecting ',' or '}'
_O_AFTER_COMMA = 4   # expecting a key (a '}' here is a trailing comma)


def _take_value(s, i, stack):
    """Consume one value starting at s[i].

    Atoms become the pending value; containers are pushed onto the stack
    (in which case the pending slot stays _MISSING).
    """
    kind, value, j = _value_at(s, i)
    if kind == "array":
        stack.append(["A", [], _A_OPEN, None])
        return _MISSING, j
    if kind == "object":
        stack.append(["O", {}, _O_OPEN, None])
        return _MISSING, j
    return value, j


def _parse_document(s):
    n = len(s)
    stack = []      # frames: [kind, container, state, current_key]
    pending = _MISSING
    i = 0

    while True:
        if pending is not _MISSING:
            # A finished value is waiting: attach it to its parent, or, at
            # the top level, finish the document.
            if not stack:
                i = _skip_ws(s, i, n)
                if i != n:
                    raise _ParseError    # trailing garbage
                return pending
            frame = stack[-1]
            if frame[0] == "A":
                frame[1].append(pending)
                frame[2] = _A_AFTER_VALUE
            else:
                frame[1][frame[3]] = pending
                frame[2] = _O_AFTER_VALUE
            pending = _MISSING
            continue

        if not stack:
            # Parse the root value.
            i = _skip_ws(s, i, n)
            if i >= n:
                raise _ParseError        # empty document
            pending, i = _take_value(s, i, stack)
            continue

        frame = stack[-1]
        i = _skip_ws(s, i, n)

        if frame[0] == "A":
            state = frame[2]
            if state == _A_OPEN or state == _A_AFTER_COMMA:
                if i < n and s[i] == "]":
                    if state == _A_AFTER_COMMA:
                        raise _ParseError    # trailing comma
                    pending = frame[1]
                    stack.pop()
                    continue
                if i >= n:
                    raise _ParseError        # unterminated array
                pending, i = _take_value(s, i, stack)
            else:                            # _A_AFTER_VALUE
                if i >= n:
                    raise _ParseError        # unterminated array
                c = s[i]
                if c == ",":
                    frame[2] = _A_AFTER_COMMA
                    i += 1
                elif c == "]":
                    pending = frame[1]
                    stack.pop()
                else:
                    raise _ParseError        # missing comma
        else:                                # object frame
            state = frame[2]
            if state == _O_OPEN or state == _O_AFTER_COMMA:
                if i < n and s[i] == "}":
                    if state == _O_AFTER_COMMA:
                        raise _ParseError    # trailing comma
                    pending = frame[1]
                    stack.pop()
                    continue
                if i >= n or s[i] != '"':
                    raise _ParseError        # object keys must be strings
                frame[3], i = _parse_string(s, i)
                frame[2] = _O_AFTER_KEY
            elif state == _O_AFTER_KEY:
                if i >= n or s[i] != ":":
                    raise _ParseError        # missing colon
                frame[2] = _O_EXPECT_VALUE
                i += 1
            elif state == _O_EXPECT_VALUE:
                if i >= n:
                    raise _ParseError        # unterminated object
                pending, i = _take_value(s, i, stack)
            else:                            # _O_AFTER_VALUE
                if i >= n:
                    raise _ParseError        # unterminated object
                c = s[i]
                if c == ",":
                    frame[2] = _O_AFTER_COMMA
                    i += 1
                elif c == "}":
                    pending = frame[1]
                    stack.pop()
                else:
                    raise _ParseError        # missing comma


def parse(text: str):
    """Parse a JSON document into Python objects.

    Returns dict / list / str / int / float / True / False / None, or None
    when `text` is not strictly valid JSON.
    """
    if not isinstance(text, str):
        return None
    try:
        return _parse_document(text)
    except _ParseError:
        return None
