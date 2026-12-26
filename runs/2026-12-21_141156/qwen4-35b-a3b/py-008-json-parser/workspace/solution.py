"""solution.py

A completely self-contained JSON parser.

    parse(text) -> the Python object encoded by the JSON document *text*,
                   or ``None`` when *text* is not valid JSON.

No JSON module (standard library or otherwise) is used: the document is
scanned by a tiny finite-state machine that keeps the open containers on an
explicit stack, so even deeply nested documents are parsed without touching
the interpreter's recursion limit.

Supported grammar (RFC 8259, strict flavour)::

    value   = "true" | "false" | "null" | number | string | array | object
    array   = "[" ws [ value *( ws "," ws value ) ] ws "]"
    object  = "{" ws [ member *( ws "," ws member ) ] ws "}"
    member  = string ws ":" ws value
    string  = '"' *( unescaped / escape ) '"'
    escape  = 'u' HEX4 | '"' | "\" | "/" | "b" | "f" | "n" | "r" | "t"
    number  = "-"? ( "0" | [1-9] dig* ) [ "." dig+ ] [ ("e"|"E") sign? dig+ ]

Anything that does not fit -- trailing commas, single quotes, bare words,
leading zeroes such as ``007``, unterminated strings or containers, missing
commas/colons, stray text after the document -- makes ``parse`` return
``None``.
"""

__all__ = ["parse", "JsonParseError"]


# --------------------------------------------------------------------------- #
# Character classes and constants
# --------------------------------------------------------------------------- #
_WHITESPACE = frozenset(" \t\n\r")          # the only legal JSON whitespace
_DIGITS = frozenset("0123456789")
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")

_STRING_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}

_KEYWORDS = (("true", True), ("false", False), ("null", None))

# States of the scanner ------------------------------------------------------
_ST_VALUE = 0          # a value must start here
_ST_KEY = 1            # inside an object: a quoted key must come next
_ST_COLON = 2          # a ':' must come next
_ST_TAIL_OBJECT = 3    # after a member value: ',' or '}'
_ST_TAIL_ARRAY = 4     # after an element value: ',' or ']'
_ST_HEAD_OBJECT = 5    # just after '{': '}' or a key
_ST_HEAD_ARRAY = 6     # just after '[': ']' or a value
_ST_FINISHED = 7       # document complete, only whitespace may follow

_NO_KEY = object()     # sentinel: this object frame is waiting for a key


class JsonParseError(ValueError):
    """Internal signal: the scanned text is not valid JSON."""


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def _hex4(text, pos):
    """Read four hexadecimal digits at *pos*.

    Returns ``(value, position_after_digits)``.
    """
    digits = text[pos:pos + 4]
    if len(digits) != 4:
        raise JsonParseError("truncated \\u escape")
    value = 0
    for char in digits:
        if char not in _HEX_DIGITS:
            raise JsonParseError("bad digit in \\u escape")
        value = value * 16 + int(char, 16)
    return value, pos + 4


def _store(stack, value):
    """Attach a completed *value* to the innermost open container.

    *stack* is guaranteed to be non-empty; returns the next scanner state.
    """
    frame = stack[-1]
    if frame[0]:                      # an object
        key = frame[2]
        if key is _NO_KEY:
            raise JsonParseError("object value without a key")
        frame[1][key] = value         # later duplicates overwrite earlier ones
        frame[2] = _NO_KEY
        return _ST_TAIL_OBJECT
    frame[1].append(value)            # an array
    return _ST_TAIL_ARRAY


def _complete(stack, value):
    """Same as :func:`_store` but copes with a finished root document."""
    if not stack:
        return True, _ST_FINISHED     # the value *is* the whole document
    return False, _store(stack, value)


# --------------------------------------------------------------------------- #
# The scanner
# --------------------------------------------------------------------------- #
class _Scanner(object):

    def __init__(self, text):
        self._text = text
        self._end = len(text)

    # -- strings -------------------------------------------------------- #
    def read_string(self, pos):
        """Scan a quoted string beginning at *pos* (which holds the quote)."""
        text = self._text
        end = self._end
        pos += 1                       # skip the opening quote
        pieces = []
        start = pos
        while True:
            if pos >= end:
                raise JsonParseError("unterminated string")
            char = text[pos]
            if char == '"':
                pieces.append(text[start:pos])
                return "".join(pieces), pos + 1
            if char < " ":             # raw control character is illegal
                raise JsonParseError("control character inside a string")
            if char != "\\":
                pos += 1
                continue

            # -- escape sequence ----------------------------------------
            if pos + 1 >= end:
                raise JsonParseError("unterminated escape sequence")
            pieces.append(text[start:pos])
            esc = text[pos + 1]
            if esc in _STRING_ESCAPES:
                pieces.append(_STRING_ESCAPES[esc])
                pos += 2
            elif esc == "u":
                code, pos = _hex4(text, pos + 2)
                # Join a surrogate pair into a single character.
                if 0xD800 <= code <= 0xDBFF and pos + 6 <= end \
                        and text[pos] == "\\" and text[pos + 1] == "u":
                    low, nxt = _hex4(text, pos + 2)
                    if 0xDC00 <= low <= 0xDFFF:
                        code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        pos = nxt
                pieces.append(chr(code))
            else:
                raise JsonParseError("unknown escape sequence")
            start = pos

    # -- numbers -------------------------------------------------------- #
    def read_number(self, pos):
        """Scan a JSON number; return ``(int|float, position_after)``."""
        text = self._text
        end = self._end
        start = pos
        if pos < end and text[pos] == "-":
            pos += 1
        if pos >= end:
            raise JsonParseError("malformed number")
        if text[pos] == "0":                       # a lone zero
            pos += 1
        elif "1" <= text[pos] <= "9":              # or a non-zero lead digit
            pos += 1
            while pos < end and text[pos] in _DIGITS:
                pos += 1
        else:
            raise JsonParseError("malformed number")

        real = False                               # saw '.' or exponent?
        if pos < end and text[pos] == ".":
            real = True
            pos += 1
            if pos >= end or text[pos] not in _DIGITS:
                raise JsonParseError("digits required after the decimal point")
            while pos < end and text[pos] in _DIGITS:
                pos += 1
        if pos < end and (text[pos] == "e" or text[pos] == "E"):
            real = True
            pos += 1
            if pos < end and (text[pos] == "+" or text[pos] == "-"):
                pos += 1
            if pos >= end or text[pos] not in _DIGITS:
                raise JsonParseError("digits required in the exponent")
            while pos < end and text[pos] in _DIGITS:
                pos += 1

        token = text[start:pos]
        if real:
            return float(token), pos
        return int(token), pos                     # ints stay ints

    # -- scalars -------------------------------------------------------- #
    def read_scalar(self, pos, char):
        """Dispatch on *char* (already peeked) and read the value at *pos*."""
        if char == '"':
            return self.read_string(pos)
        if char == "-" or char in _DIGITS:
            return self.read_number(pos)
        for word, value in _KEYWORDS:
            if char == word[0]:
                stop = pos + len(word)
                if self._text[pos:stop] != word:
                    raise JsonParseError("invalid literal")
                if stop < self._end and (
                        self._text[stop].isalnum() or self._text[stop] == "_"):
                    raise JsonParseError("bare word")
                return value, stop
        raise JsonParseError("unexpected character")

    # -- main loop ------------------------------------------------------ #
    def run(self):
        text = self._text
        end = self._end
        pos = 0
        stack = []                  # frames: [is_object, container, pending_key]
        state = _ST_VALUE
        result = None

        while True:
            # ---- skip insignificant whitespace ------------------------ #
            while pos < end and text[pos] in _WHITESPACE:
                pos += 1
            if pos >= end:
                if state != _ST_FINISHED:
                    raise JsonParseError("unexpected end of input")
                return result

            char = text[pos]

            # ---- closing brackets ------------------------------------ #
            if char == "}" and state in (_ST_TAIL_OBJECT, _ST_HEAD_OBJECT):
                pos += 1
                frame = stack.pop()
                is_root, state = _complete(stack, frame[1])
                if is_root:
                    result = frame[1]
                continue
            if char == "]" and state in (_ST_TAIL_ARRAY, _ST_HEAD_ARRAY):
                pos += 1
                frame = stack.pop()
                is_root, state = _complete(stack, frame[1])
                if is_root:
                    result = frame[1]
                continue

            # ---- separators ------------------------------------------ #
            if char == ",":
                pos += 1
                if state == _ST_TAIL_OBJECT:
                    state = _ST_KEY
                elif state == _ST_TAIL_ARRAY:
                    state = _ST_VALUE
                else:
                    raise JsonParseError("unexpected ','")
                continue

            # ---- normalise the "just opened" states ------------------ #
            if state == _ST_HEAD_ARRAY:
                state = _ST_VALUE
            elif state == _ST_HEAD_OBJECT:
                state = _ST_KEY

            # ---- dispatch -------------------------------------------- #
            if state == _ST_VALUE:
                if char == "{":
                    pos += 1
                    stack.append([True, {}, _NO_KEY])
                    state = _ST_HEAD_OBJECT
                elif char == "[":
                    pos += 1
                    stack.append([False, [], _NO_KEY])
                    state = _ST_HEAD_ARRAY
                else:
                    value, pos = self.read_scalar(pos, char)
                    is_root, state = _complete(stack, value)
                    if is_root:
                        result = value
            elif state == _ST_KEY:
                if char != '"':
                    raise JsonParseError("object keys must be strings")
                key, pos = self.read_string(pos)
                stack[-1][2] = key
                state = _ST_COLON
            elif state == _ST_COLON:
                if char != ":":
                    raise JsonParseError("':' expected after a key")
                pos += 1
                state = _ST_VALUE
            else:
                # _ST_FINISHED (trailing garbage) or a mismatched bracket.
                raise JsonParseError("unexpected content")


# --------------------------------------------------------------------------- #
# Public entry point
# --------------------------------------------------------------------------- #
def parse(text: str):
    """Parse the JSON document *text* and return the equivalent Python object.

    Returns ``None`` when *text* is not a valid JSON document.
    """
    if not isinstance(text, str):
        return None
    try:
        return _Scanner(text).run()
    except Exception:               # every malformed document lands here
        return None
