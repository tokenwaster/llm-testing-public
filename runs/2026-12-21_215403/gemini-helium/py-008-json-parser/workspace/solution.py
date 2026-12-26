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


class _ParseError(Exception):
    pass


def parse(text: str):
    """Parse a JSON document into the equivalent Python object, or return None if invalid."""
    if not isinstance(text, str):
        return None

    n = len(text)
    pos = 0

    def skip_ws() -> None:
        nonlocal pos
        while pos < n and text[pos] in _WHITESPACE:
            pos += 1

    def parse_string() -> str:
        nonlocal pos
        pos += 1  # skip opening '"'
        parts = []
        chunk_start = pos
        while pos < n:
            ch = text[pos]
            if ch == '"':
                parts.append(text[chunk_start:pos])
                pos += 1
                return "".join(parts)
            if ch == "\\":
                parts.append(text[chunk_start:pos])
                pos += 1
                if pos >= n:
                    raise _ParseError
                esc = text[pos]
                mapped = _ESCAPES.get(esc)
                if mapped is not None:
                    parts.append(mapped)
                    pos += 1
                elif esc == "u":
                    hex_end = pos + 5
                    if hex_end > n:
                        raise _ParseError
                    hex_str = text[pos + 1:hex_end]
                    if not all(c in _HEX_DIGITS for c in hex_str):
                        raise _ParseError
                    code = int(hex_str, 16)
                    pos = hex_end
                    if (
                        0xD800 <= code <= 0xDBFF
                        and pos + 6 <= n
                        and text[pos] == "\\"
                        and text[pos + 1] == "u"
                    ):
                        low_str = text[pos + 2:pos + 6]
                        if all(c in _HEX_DIGITS for c in low_str):
                            low = int(low_str, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                                pos += 6
                    parts.append(chr(code))
                else:
                    raise _ParseError
                chunk_start = pos
            elif ord(ch) < 0x20:
                raise _ParseError
            else:
                pos += 1
        raise _ParseError

    def parse_number():
        nonlocal pos
        start = pos
        if text[pos] == "-":
            pos += 1
            if pos >= n:
                raise _ParseError

        ch = text[pos]
        if ch == "0":
            pos += 1
        elif "1" <= ch <= "9":
            pos += 1
            while pos < n and "0" <= text[pos] <= "9":
                pos += 1
        else:
            raise _ParseError

        is_float = False
        if pos < n and text[pos] == ".":
            is_float = True
            pos += 1
            if pos >= n or not ("0" <= text[pos] <= "9"):
                raise _ParseError
            while pos < n and "0" <= text[pos] <= "9":
                pos += 1

        if pos < n and text[pos] in ("e", "E"):
            is_float = True
            pos += 1
            if pos < n and text[pos] in ("+", "-"):
                pos += 1
            if pos >= n or not ("0" <= text[pos] <= "9"):
                raise _ParseError
            while pos < n and "0" <= text[pos] <= "9":
                pos += 1

        raw = text[start:pos]
        return float(raw) if is_float else int(raw)

    # Explicit stack frames: (0, list_obj, None) for arrays, (1, dict_obj, key) for objects.
    stack = []
    try:
        while True:
            skip_ws()
            if pos >= n:
                return None

            ch = text[pos]
            if ch == "{":
                pos += 1
                obj = {}
                skip_ws()
                if pos >= n:
                    return None
                if text[pos] == "}":
                    pos += 1
                    value = obj
                else:
                    if text[pos] != '"':
                        return None
                    key = parse_string()
                    skip_ws()
                    if pos >= n or text[pos] != ":":
                        return None
                    pos += 1
                    stack.append((1, obj, key))
                    continue
            elif ch == "[":
                pos += 1
                arr = []
                skip_ws()
                if pos >= n:
                    return None
                if text[pos] == "]":
                    pos += 1
                    value = arr
                else:
                    stack.append((0, arr, None))
                    continue
            elif ch == '"':
                value = parse_string()
            elif ch == "t":
                if text[pos:pos + 4] != "true":
                    return None
                pos += 4
                value = True
            elif ch == "f":
                if text[pos:pos + 5] != "false":
                    return None
                pos += 5
                value = False
            elif ch == "n":
                if text[pos:pos + 4] != "null":
                    return None
                pos += 4
                value = None
            elif ch == "-" or ("0" <= ch <= "9"):
                value = parse_number()
            else:
                return None

            while stack:
                kind, container, key = stack[-1]
                if kind == 0:
                    container.append(value)
                    skip_ws()
                    if pos >= n:
                        return None
                    delim = text[pos]
                    if delim == ",":
                        pos += 1
                        break
                    if delim == "]":
                        pos += 1
                        stack.pop()
                        value = container
                    else:
                        return None
                else:
                    container[key] = value
                    skip_ws()
                    if pos >= n:
                        return None
                    delim = text[pos]
                    if delim == ",":
                        pos += 1
                        skip_ws()
                        if pos >= n or text[pos] != '"':
                            return None
                        new_key = parse_string()
                        skip_ws()
                        if pos >= n or text[pos] != ":":
                            return None
                        pos += 1
                        stack[-1] = (1, container, new_key)
                        break
                    if delim == "}":
                        pos += 1
                        stack.pop()
                        value = container
                    else:
                        return None
            else:
                skip_ws()
                if pos != n:
                    return None
                return value
    except _ParseError:
        return None
