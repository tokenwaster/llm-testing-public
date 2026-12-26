def parse(text: str):
    pos = 0
    length = len(text)

    def skip_ws():
        nonlocal pos
        while pos < length and text[pos] in ' \t\n\r':
            pos += 1

    def parse_value():
        skip_ws()
        if pos >= length:
            return None, False
        c = text[pos]
        if c == '"':
            return parse_string()
        if c == '{':
            return parse_object()
        if c == '[':
            return parse_array()
        if c == 't':
            return parse_literal('true', True)
        if c == 'f':
            return parse_literal('false', False)
        if c == 'n':
            return parse_literal('null', None)
        if c == '-' or c.isdigit():
            return parse_number()
        return None, False

    def parse_literal(word, value):
        nonlocal pos
        if text[pos:pos+len(word)] == word:
            pos += len(word)
            return value, True
        return None, False

    def parse_string():
        nonlocal pos
        if pos >= length or text[pos] != '"':
            return None, False
        pos += 1
        chars = []
        escape_map = {'"': '"', '\\': '\\', '/': '/', 'b': '\b', 'f': '\f', 'n': '\n', 'r': '\r', 't': '\t'}
        while pos < length:
            c = text[pos]
            if c == '"':
                pos += 1
                return ''.join(chars), True
            if c == '\\':
                pos += 1
                if pos >= length:
                    return None, False
                esc = text[pos]
                if esc in escape_map:
                    chars.append(escape_map[esc])
                    pos += 1
                elif esc == 'u':
                    pos += 1
                    if pos + 4 > length:
                        return None, False
                    hex_str = text[pos:pos+4]
                    if not all(h in '0123456789abcdefABCDEF' for h in hex_str):
                        return None, False
                    code = int(hex_str, 16)
                    # Handle surrogate pairs
                    if 0xD800 <= code <= 0xDBFF:
                        pos += 4
                        if pos + 2 > length or text[pos] != '\\' or text[pos+1] != 'u':
                            return None, False
                        pos += 2
                        if pos + 4 > length:
                            return None, False
                        hex2 = text[pos:pos+4]
                        if not all(h in '0123456789abcdefABCDEF' for h in hex2):
                            return None, False
                        code2 = int(hex2, 16)
                        if not (0xDC00 <= code2 <= 0xDFFF):
                            return None, False
                        code = 0x10000 + (code - 0xD800) * 0x400 + (code2 - 0xDC00)
                        pos += 4
                    else:
                        pos += 4
                    chars.append(chr(code))
                else:
                    return None, False
            elif ord(c) < 0x20:
                return None, False
            else:
                chars.append(c)
                pos += 1
        return None, False

    def parse_number():
        nonlocal pos
        start = pos
        is_float = False
        if pos < length and text[pos] == '-':
            pos += 1
        if pos >= length or not text[pos].isdigit():
            pos = start
            return None, False
        if text[pos] == '0':
            pos += 1
            if pos < length and text[pos].isdigit():
                pos = start
                return None, False
        else:
            while pos < length and text[pos].isdigit():
                pos += 1
        if pos < length and text[pos] == '.':
            is_float = True
            pos += 1
            if pos >= length or not text[pos].isdigit():
                pos = start
                return None, False
            while pos < length and text[pos].isdigit():
                pos += 1
        if pos < length and text[pos] in 'eE':
            is_float = True
            pos += 1
            if pos < length and text[pos] in '+-':
                pos += 1
            if pos >= length or not text[pos].isdigit():
                pos = start
                return None, False
            while pos < length and text[pos].isdigit():
                pos += 1
        num_str = text[start:pos]
        if is_float:
            return float(num_str), True
        return int(num_str), True

    def parse_object():
        nonlocal pos
        if pos >= length or text[pos] != '{':
            return None, False
        pos += 1
        skip_ws()
        obj = {}
        if pos < length and text[pos] == '}':
            pos += 1
            return obj, True
        while True:
            skip_ws()
            if pos >= length or text[pos] != '"':
                return None, False
            key, ok = parse_string()
            if not ok:
                return None, False
            skip_ws()
            if pos >= length or text[pos] != ':':
                return None, False
            pos += 1
            val, ok = parse_value()
            if not ok:
                return None, False
            obj[key] = val
            skip_ws()
            if pos >= length:
                return None, False
            if text[pos] == '}':
                pos += 1
                return obj, True
            if text[pos] != ',':
                return None, False
            pos += 1
            # trailing comma check
            skip_ws()
            if pos < length and text[pos] == '}':
                return None, False

    def parse_array():
        nonlocal pos
        if pos >= length or text[pos] != '[':
            return None, False
        pos += 1
        skip_ws()
        arr = []
        if pos < length and text[pos] == ']':
            pos += 1
            return arr, True
        while True:
            val, ok = parse_value()
            if not ok:
                return None, False
            arr.append(val)
            skip_ws()
            if pos >= length:
                return None, False
            if text[pos] == ']':
                pos += 1
                return arr, True
            if text[pos] != ',':
                return None, False
            pos += 1
            # trailing comma check
            skip_ws()
            if pos < length and text[pos] == ']':
                return None, False

    result, ok = parse_value()
    if not ok:
        return None
    skip_ws()
    if pos != length:
        return None
    return result
