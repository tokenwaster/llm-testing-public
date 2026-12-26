class _ParseError(Exception):
    pass


_WHITESPACE = frozenset(" \t\n\r")
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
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


def _skip_ws(text: str, pos: int, n: int) -> int:
    while pos < n and text[pos] in _WHITESPACE:
        pos += 1
    return pos


def _parse_string(text: str, pos: int, n: int) -> tuple[str, int]:
    # Assumes text[pos] == '"'
    pos += 1
    chars: list[str] = []
    while pos < n:
        ch = text[pos]
        if ch == '"':
            return "".join(chars), pos + 1
        if ch == "\\":
            pos += 1
            if pos >= n:
                raise _ParseError("Unterminated escape sequence")
            esc = text[pos]
            if esc in _ESCAPES:
                chars.append(_ESCAPES[esc])
                pos += 1
            elif esc == "u":
                hex_part = text[pos + 1 : pos + 5]
                if len(hex_part) != 4 or not all(c in _HEX_DIGITS for c in hex_part):
                    raise _ParseError("Invalid unicode escape")
                code = int(hex_part, 16)
                pos += 5
                if 0xD800 <= code <= 0xDBFF and text[pos : pos + 2] == "\\u":
                    hex_part2 = text[pos + 2 : pos + 6]
                    if len(hex_part2) == 4 and all(c in _HEX_DIGITS for c in hex_part2):
                        code2 = int(hex_part2, 16)
                        if 0xDC00 <= code2 <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                            pos += 6
                chars.append(chr(code))
            else:
                raise _ParseError("Invalid escape character")
        elif ord(ch) < 0x20:
            raise _ParseError("Unescaped control character in string")
        else:
            chars.append(ch)
            pos += 1
    raise _ParseError("Unterminated string")


def _parse_number(text: str, pos: int, n: int) -> tuple[int | float, int]:
    start = pos
    if pos < n and text[pos] == "-":
        pos += 1

    if pos >= n:
        raise _ParseError("Invalid number")

    if text[pos] == "0":
        pos += 1
        if pos < n and "0" <= text[pos] <= "9":
            raise _ParseError("Leading zeros are not allowed")
    elif "1" <= text[pos] <= "9":
        pos += 1
        while pos < n and "0" <= text[pos] <= "9":
            pos += 1
    else:
        raise _ParseError("Invalid number")

    is_float = False

    if pos < n and text[pos] == ".":
        is_float = True
        pos += 1
        if pos >= n or not ("0" <= text[pos] <= "9"):
            raise _ParseError("Missing fraction digits")
        while pos < n and "0" <= text[pos] <= "9":
            pos += 1

    if pos < n and text[pos] in ("e", "E"):
        is_float = True
        pos += 1
        if pos < n and text[pos] in ("+", "-"):
            pos += 1
        if pos >= n or not ("0" <= text[pos] <= "9"):
            raise _ParseError("Missing exponent digits")
        while pos < n and "0" <= text[pos] <= "9":
            pos += 1

    num_str = text[start:pos]
    return (float(num_str) if is_float else int(num_str)), pos


def _parse_array(text: str, pos: int, n: int) -> tuple[list, int]:
    # Assumes text[pos] == '['
    pos = _skip_ws(text, pos + 1, n)
    if pos < n and text[pos] == "]":
        return [], pos + 1

    result: list = []
    while True:
        val, pos = _parse_value(text, pos, n)
        result.append(val)
        pos = _skip_ws(text, pos, n)
        if pos >= n:
            raise _ParseError("Unterminated array")
        ch = text[pos]
        if ch == "]":
            return result, pos + 1
        if ch == ",":
            pos = _skip_ws(text, pos + 1, n)
        else:
            raise _ParseError("Expected ',' or ']' in array")


def _parse_object(text: str, pos: int, n: int) -> tuple[dict, int]:
    # Assumes text[pos] == '{'
    pos = _skip_ws(text, pos + 1, n)
    if pos < n and text[pos] == "}":
        return {}, pos + 1

    result: dict = {}
    while True:
        if pos >= n or text[pos] != '"':
            raise _ParseError("Expected string key in object")
        key, pos = _parse_string(text, pos, n)
        pos = _skip_ws(text, pos, n)
        if pos >= n or text[pos] != ":":
            raise _ParseError("Expected ':' after key in object")
        pos = _skip_ws(text, pos + 1, n)
        val, pos = _parse_value(text, pos, n)
        result[key] = val
        pos = _skip_ws(text, pos, n)
        if pos >= n:
            raise _ParseError("Unterminated object")
        ch = text[pos]
        if ch == "}":
            return result, pos + 1
        if ch == ",":
            pos = _skip_ws(text, pos + 1, n)
        else:
            raise _ParseError("Expected ',' or '}' in object")


def _parse_value(text: str, pos: int, n: int) -> tuple[object, int]:
    if pos >= n:
        raise _ParseError("Unexpected end of input")

    ch = text[pos]
    if ch == '"':
        return _parse_string(text, pos, n)
    if ch == "{":
        return _parse_object(text, pos, n)
    if ch == "[":
        return _parse_array(text, pos, n)
    if ch == "-" or ("0" <= ch <= "9"):
        return _parse_number(text, pos, n)
    if text.startswith("true", pos):
        return True, pos + 4
    if text.startswith("false", pos):
        return False, pos + 5
    if text.startswith("null", pos):
        return None, pos + 4

    raise _ParseError("Unexpected character")


def parse(text: str):
    if not isinstance(text, str):
        return None
    n = len(text)
    try:
        pos = _skip_ws(text, 0, n)
        val, pos = _parse_value(text, pos, n)
        pos = _skip_ws(text, pos, n)
        if pos != n:
            return None
        return val
    except (_ParseError, RecursionError, ValueError):
        return None
