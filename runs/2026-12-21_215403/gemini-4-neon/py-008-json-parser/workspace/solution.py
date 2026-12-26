_ESCAPES = {
    '"': '"',
    '\\': '\\',
    '/': '/',
    'b': '\b',
    'f': '\f',
    'n': '\n',
    'r': '\r',
    't': '\t',
}

_HEX_DIGITS = frozenset('0123456789abcdefABCDEF')


class _ParseError(Exception):
    pass


def _parse_string(text: str, pos: int, n: int):
    pos += 1
    chunks = []
    start = pos

    while pos < n:
        ch = text[pos]
        if ch == '"':
            if start < pos:
                chunks.append(text[start:pos])
            return ''.join(chunks), pos + 1
        if ch == '\\':
            if start < pos:
                chunks.append(text[start:pos])
            pos += 1
            if pos >= n:
                raise _ParseError()
            esc = text[pos]
            mapped = _ESCAPES.get(esc)
            if mapped is not None:
                chunks.append(mapped)
                pos += 1
            elif esc == 'u':
                pos += 1
                if pos + 4 > n:
                    raise _ParseError()
                hex_str = text[pos:pos + 4]
                if not all(c in _HEX_DIGITS for c in hex_str):
                    raise _ParseError()
                code = int(hex_str, 16)
                pos += 4
                if 0xD800 <= code <= 0xDBFF:
                    if pos + 6 <= n and text[pos] == '\\' and text[pos + 1] == 'u':
                        low_hex = text[pos + 2:pos + 6]
                        if all(c in _HEX_DIGITS for c in low_hex):
                            low = int(low_hex, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                                pos += 6
                chunks.append(chr(code))
            else:
                raise _ParseError()
            start = pos
        elif ord(ch) < 0x20:
            raise _ParseError()
        else:
            pos += 1

    raise _ParseError()


def _parse_number(text: str, pos: int, n: int):
    start = pos
    if text[pos] == '-':
        pos += 1
        if pos >= n:
            raise _ParseError()

    ch = text[pos]
    if ch == '0':
        pos += 1
    elif '1' <= ch <= '9':
        pos += 1
        while pos < n and '0' <= text[pos] <= '9':
            pos += 1
    else:
        raise _ParseError()

    is_float = False

    if pos < n and text[pos] == '.':
        is_float = True
        pos += 1
        if pos >= n or not ('0' <= text[pos] <= '9'):
            raise _ParseError()
        pos += 1
        while pos < n and '0' <= text[pos] <= '9':
            pos += 1

    if pos < n and (text[pos] == 'e' or text[pos] == 'E'):
        is_float = True
        pos += 1
        if pos < n and (text[pos] == '+' or text[pos] == '-'):
            pos += 1
        if pos >= n or not ('0' <= text[pos] <= '9'):
            raise _ParseError()
        pos += 1
        while pos < n and '0' <= text[pos] <= '9':
            pos += 1

    num_str = text[start:pos]
    return (float(num_str) if is_float else int(num_str)), pos


def parse(text: str):
    if not isinstance(text, str):
        return None

    n = len(text)
    pos = 0
    stack = []

    try:
        while True:
            while pos < n and text[pos] in ' \t\n\r':
                pos += 1
            if pos >= n:
                return None

            ch = text[pos]
            if ch == '{':
                pos += 1
                while pos < n and text[pos] in ' \t\n\r':
                    pos += 1
                if pos >= n:
                    return None
                if text[pos] == '}':
                    pos += 1
                    val = {}
                else:
                    if text[pos] != '"':
                        return None
                    key, pos = _parse_string(text, pos, n)
                    while pos < n and text[pos] in ' \t\n\r':
                        pos += 1
                    if pos >= n or text[pos] != ':':
                        return None
                    pos += 1
                    stack.append(({}, key))
                    continue
            elif ch == '[':
                pos += 1
                while pos < n and text[pos] in ' \t\n\r':
                    pos += 1
                if pos >= n:
                    return None
                if text[pos] == ']':
                    pos += 1
                    val = []
                else:
                    stack.append([])
                    continue
            elif ch == '"':
                val, pos = _parse_string(text, pos, n)
            elif ch == '-' or '0' <= ch <= '9':
                val, pos = _parse_number(text, pos, n)
            elif ch == 't':
                if text[pos:pos + 4] != 'true':
                    return None
                pos += 4
                val = True
            elif ch == 'f':
                if text[pos:pos + 5] != 'false':
                    return None
                pos += 5
                val = False
            elif ch == 'n':
                if text[pos:pos + 4] != 'null':
                    return None
                pos += 4
                val = None
            else:
                return None

            while stack:
                top = stack[-1]
                if type(top) is list:
                    top.append(val)
                    while pos < n and text[pos] in ' \t\n\r':
                        pos += 1
                    if pos >= n:
                        return None
                    sep = text[pos]
                    if sep == ',':
                        pos += 1
                        break
                    if sep == ']':
                        pos += 1
                        val = stack.pop()
                    else:
                        return None
                else:
                    obj, key = top
                    obj[key] = val
                    while pos < n and text[pos] in ' \t\n\r':
                        pos += 1
                    if pos >= n:
                        return None
                    sep = text[pos]
                    if sep == ',':
                        pos += 1
                        while pos < n and text[pos] in ' \t\n\r':
                            pos += 1
                        if pos >= n or text[pos] != '"':
                            return None
                        new_key, pos = _parse_string(text, pos, n)
                        while pos < n and text[pos] in ' \t\n\r':
                            pos += 1
                        if pos >= n or text[pos] != ':':
                            return None
                        pos += 1
                        stack[-1] = (obj, new_key)
                        break
                    if sep == '}':
                        pos += 1
                        val = obj
                        stack.pop()
                    else:
                        return None
            else:
                while pos < n and text[pos] in ' \t\n\r':
                    pos += 1
                if pos != n:
                    return None
                return val
    except _ParseError:
        return None
