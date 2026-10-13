def parse(text: str):
    """Parse a JSON document and return the equivalent Python object.

    Returns None if the input is not valid JSON (mirroring the ambiguity
    that valid JSON `null` also maps to None).
    """
    if not isinstance(text, str):
        return None

    n = len(text)
    pos = 0

    class _Error(Exception):
        pass

    _WS = ' \t\n\r'
    _HEX = set('0123456789abcdefABCDEF')

    def skip_ws():
        nonlocal pos
        while pos < n and text[pos] in _WS:
            pos += 1

    def parse_string():
        nonlocal pos
        pos += 1  # consume opening quote
        buf = []
        while True:
            if pos >= n:
                raise _Error('unterminated string')
            c = text[pos]
            if c == '"':
                pos += 1
                return ''.join(buf)
            if c == '\\':
                pos += 1
                if pos >= n:
                    raise _Error('bad escape')
                e = text[pos]
                pos += 1
                if e == '"':
                    buf.append('"')
                elif e == '\\':
                    buf.append('\\')
                elif e == '/':
                    buf.append('/')
                elif e == 'b':
                    buf.append('\b')
                elif e == 'f':
                    buf.append('\f')
                elif e == 'n':
                    buf.append('\n')
                elif e == 'r':
                    buf.append('\r')
                elif e == 't':
                    buf.append('\t')
                elif e == 'u':
                    h = text[pos:pos + 4]
                    if len(h) != 4 or any(ch not in _HEX for ch in h):
                        raise _Error('bad unicode escape')
                    code = int(h, 16)
                    pos += 4
                    if 0xD800 <= code <= 0xDBFF:
                        # Possible surrogate pair: \uD8xx\uDExx
                        if text[pos:pos + 2] == '\\u':
                            h2 = text[pos + 2:pos + 6]
                            if len(h2) == 4 and all(ch in _HEX for ch in h2):
                                lo = int(h2, 16)
                                if 0xDC00 <= lo <= 0xDFFF:
                                    code = (0x10000
                                            + ((code - 0xD800) << 10)
                                            + (lo - 0xDC00))
                                    pos += 6
                    buf.append(chr(code))
                else:
                    raise _Error('bad escape character')
            else:
                if ord(c) < 0x20:
                    raise _Error('raw control character in string')
                buf.append(c)
                pos += 1

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and text[pos] == '-':
            pos += 1
        # At least one digit required for the integer part.
        if pos >= n or not ('0' <= text[pos] <= '9'):
            raise _Error('bad number')
        if text[pos] == '0':
            pos += 1
            # Leading zeros are not allowed: 007, 00.5, -01 ...
            if pos < n and '0' <= text[pos] <= '9':
                raise _Error('leading zero')
        else:
            while pos < n and '0' <= text[pos] <= '9':
                pos += 1
        is_float = False
        if pos < n and text[pos] == '.':
            is_float = True
            pos += 1
            if pos >= n or not ('0' <= text[pos] <= '9'):
                raise _Error('bad fraction')
            while pos < n and '0' <= text[pos] <= '9':
                pos += 1
        if pos < n and (text[pos] == 'e' or text[pos] == 'E'):
            is_float = True
            pos += 1
            if pos < n and (text[pos] == '+' or text[pos] == '-'):
                pos += 1
            if pos >= n or not ('0' <= text[pos] <= '9'):
                raise _Error('bad exponent')
            while pos < n and '0' <= text[pos] <= '9':
                pos += 1
        s = text[start:pos]
        return float(s) if is_float else int(s)

    def parse_object():
        nonlocal pos
        pos += 1  # consume '{'
        obj = {}
        skip_ws()
        if pos < n and text[pos] == '}':
            pos += 1
            return obj
        while True:
            skip_ws()
            if pos >= n or text[pos] != '"':
                raise _Error('expected string key')
            key = parse_string()
            skip_ws()
            if pos >= n or text[pos] != ':':
                raise _Error('expected colon')
            pos += 1
            obj[key] = parse_value()
            skip_ws()
            if pos >= n:
                raise _Error('unterminated object')
            if text[pos] == ',':
                pos += 1
            elif text[pos] == '}':
                pos += 1
                return obj
            else:
                raise _Error('expected , or } in object')

    def parse_array():
        nonlocal pos
        pos += 1  # consume '['
        arr = []
        skip_ws()
        if pos < n and text[pos] == ']':
            pos += 1
            return arr
        while True:
            arr.append(parse_value())
            skip_ws()
            if pos >= n:
                raise _Error('unterminated array')
            if text[pos] == ',':
                pos += 1
            elif text[pos] == ']':
                pos += 1
                return arr
            else:
                raise _Error('expected , or ] in array')

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            raise _Error('unexpected end of input')
        c = text[pos]
        if c == '{':
            return parse_object()
        if c == '[':
            return parse_array()
        if c == '"':
            return parse_string()
        if c == 't':
            if text[pos:pos + 4] == 'true':
                pos += 4
                return True
            raise _Error('bad literal')
        if c == 'f':
            if text[pos:pos + 5] == 'false':
                pos += 5
                return False
            raise _Error('bad literal')
        if c == 'n':
            if text[pos:pos + 4] == 'null':
                pos += 4
                return None
            raise _Error('bad literal')
        if c == '-' or '0' <= c <= '9':
            return parse_number()
        raise _Error('unexpected character')

    try:
        result = parse_value()
    except _Error:
        return None
    except RecursionError:
        return None

    # Reject trailing garbage after the document.
    skip_ws()
    if pos != n:
        return None
    return result
