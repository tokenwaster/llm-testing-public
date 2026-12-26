_UNSET = object()


def parse(text: str):
    n = len(text)
    pos = 0

    def is_digit(c):
        return '0' <= c <= '9'

    def skip_ws():
        nonlocal pos
        while pos < n and text[pos] in ' \t\n\r':
            pos += 1

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            return _UNSET
        c = text[pos]
        if c == '{':
            return parse_object()
        if c == '[':
            return parse_array()
        if c == '"':
            return parse_string()
        if c == '-' or is_digit(c):
            return parse_number()
        if c == 't' or c == 'f':
            return parse_bool()
        if c == 'n':
            return parse_null()
        return _UNSET

    def parse_object():
        nonlocal pos
        pos += 1  # consume '{'
        result = {}
        skip_ws()
        if pos < n and text[pos] == '}':
            pos += 1
            return result
        while True:
            skip_ws()
            if pos >= n or text[pos] != '"':
                return None
            key = parse_string()
            if key is _UNSET:
                return None
            skip_ws()
            if pos >= n or text[pos] != ':':
                return None
            pos += 1  # consume ':'
            val = parse_value()
            if val is _UNSET:
                return None
            result[key] = val
            skip_ws()
            if pos >= n:
                return None
            c = text[pos]
            if c == ',':
                pos += 1
                continue
            if c == '}':
                pos += 1
                return result
            return None

    def parse_array():
        nonlocal pos
        pos += 1  # consume '['
        result = []
        skip_ws()
        if pos < n and text[pos] == ']':
            pos += 1
            return result
        while True:
            val = parse_value()
            if val is _UNSET:
                return None
            result.append(val)
            skip_ws()
            if pos >= n:
                return None
            c = text[pos]
            if c == ',':
                pos += 1
                continue
            if c == ']':
                pos += 1
                return result
            return None

    def parse_string():
        nonlocal pos
        pos += 1  # consume opening quote
        result = []
        while True:
            if pos >= n:
                return _UNSET
            c = text[pos]
            if c == '"':
                pos += 1
                return ''.join(result)
            if c == '\\':
                pos += 1  # consume backslash
                if pos >= n:
                    return _UNSET
                esc = text[pos]
                if esc == '"':
                    result.append('"')
                elif esc == '\\':
                    result.append('\\')
                elif esc == '/':
                    result.append('/')
                elif esc == 'b':
                    result.append('\b')
                elif esc == 'f':
                    result.append('\f')
                elif esc == 'n':
                    result.append('\n')
                elif esc == 'r':
                    result.append('\r')
                elif esc == 't':
                    result.append('\t')
                elif esc == 'u':
                    if pos + 4 >= n:
                        return _UNSET
                    hex_str = text[pos + 1:pos + 5]
                    if not all(h in '0123456789abcdefABCDEF' for h in hex_str):
                        return _UNSET
                    code = int(hex_str, 16)
                    try:
                        result.append(chr(code))
                    except (ValueError, OverflowError):
                        return _UNSET
                    pos += 5
                else:
                    return _UNSET
                continue
            if ord(c) < 0x20:
                return _UNSET
            result.append(c)
            pos += 1

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and text[pos] == '-':
            pos += 1
        if pos >= n or not is_digit(text[pos]):
            return _UNSET
        if text[pos] == '0':
            pos += 1
            is_float = False
        else:
            while pos < n and is_digit(text[pos]):
                pos += 1
            is_float = False
        if pos < n and text[pos] == '.':
            is_float = True
            pos += 1
            if pos >= n or not is_digit(text[pos]):
                return _UNSET
            while pos < n and is_digit(text[pos]):
                pos += 1
        if pos < n and text[pos] in 'eE':
            is_float = True
            pos += 1
            if pos < n and text[pos] in '+-':
                pos += 1
            if pos >= n or not is_digit(text[pos]):
                return _UNSET
            while pos < n and is_digit(text[pos]):
                pos += 1
        num_str = text[start:pos]
        if is_float:
            return float(num_str)
        return int(num_str)

    def parse_bool():
        nonlocal pos
        if text[pos:pos + 4] == 'true':
            pos += 4
            return True
        if text[pos:pos + 5] == 'false':
            pos += 5
            return False
        return _UNSET

    def parse_null():
        nonlocal pos
        if text[pos:pos + 4] == 'null':
            pos += 4
            return None
        return _UNSET

    result = parse_value()
    if result is _UNSET:
        return None
    skip_ws()
    if pos != n:
        return None
    return result
