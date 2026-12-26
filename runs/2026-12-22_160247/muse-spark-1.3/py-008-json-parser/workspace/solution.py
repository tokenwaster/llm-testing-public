import sys
sys.setrecursionlimit(1000000)

def parse(text: str):
    if not isinstance(text, str):
        return None
    n = len(text)
    idx = 0

    def skip_ws():
        nonlocal idx
        while idx < n and text[idx] in ' \t\n\r':
            idx += 1

    def fail(msg=""):
        raise ValueError(msg)

    def parse_value():
        nonlocal idx
        skip_ws()
        if idx >= n:
            fail("unexpected end")
        c = text[idx]
        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return parse_string()
        elif c == 't':
            return parse_true()
        elif c == 'f':
            return parse_false()
        elif c == 'n':
            return parse_null()
        elif c == '-' or ('0' <= c <= '9'):
            return parse_number()
        else:
            fail("unexpected char")

    def parse_object():
        nonlocal idx
        idx += 1
        skip_ws()
        if idx < n and text[idx] == '}':
            idx += 1
            return {}
        obj = {}
        while True:
            skip_ws()
            if idx >= n or text[idx] != '"':
                fail("expected string key")
            key = parse_string()
            skip_ws()
            if idx >= n or text[idx] != ':':
                fail("expected colon")
            idx += 1
            val = parse_value()
            obj[key] = val
            skip_ws()
            if idx >= n:
                fail("unterminated object")
            ch = text[idx]
            if ch == '}':
                idx += 1
                return obj
            elif ch == ',':
                idx += 1
                continue
            else:
                fail("expected , or }")

    def parse_array():
        nonlocal idx
        idx += 1
        skip_ws()
        if idx < n and text[idx] == ']':
            idx += 1
            return []
        arr = []
        while True:
            val = parse_value()
            arr.append(val)
            skip_ws()
            if idx >= n:
                fail("unterminated array")
            ch = text[idx]
            if ch == ']':
                idx += 1
                return arr
            elif ch == ',':
                idx += 1
                skip_ws()
                if idx < n and text[idx] == ']':
                    fail("trailing comma")
                continue
            else:
                fail("expected , or ]")

    def parse_string():
        nonlocal idx
        idx += 1
        parts = []
        while True:
            if idx >= n:
                fail("unterminated string")
            c = text[idx]
            if c == '"':
                idx += 1
                return ''.join(parts)
            elif c == '\\':
                idx += 1
                if idx >= n:
                    fail("bad escape")
                e = text[idx]
                idx += 1
                if e == '"':
                    parts.append('"')
                elif e == '\\':
                    parts.append('\\')
                elif e == '/':
                    parts.append('/')
                elif e == 'b':
                    parts.append('\b')
                elif e == 'f':
                    parts.append('\f')
                elif e == 'n':
                    parts.append('\n')
                elif e == 'r':
                    parts.append('\r')
                elif e == 't':
                    parts.append('\t')
                elif e == 'u':
                    if idx + 4 > n:
                        fail("bad unicode escape")
                    h = text[idx:idx + 4]
                    for chh in h:
                        if chh not in '0123456789abcdefABCDEF':
                            fail("bad hex")
                    code = int(h, 16)
                    idx += 4
                    if 0xD800 <= code <= 0xDBFF:
                        if idx + 6 <= n and text[idx] == '\\' and text[idx + 1] == 'u':
                            h2 = text[idx + 2:idx + 6]
                            ok = True
                            for chh in h2:
                                if chh not in '0123456789abcdefABCDEF':
                                    ok = False
                                    break
                            if ok:
                                code2 = int(h2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    parts.append(chr(combined))
                                    idx += 6
                                    continue
                        parts.append(chr(code))
                    else:
                        parts.append(chr(code))
                else:
                    fail("bad escape")
            elif ord(c) <= 0x1F:
                fail("unescaped control")
            else:
                parts.append(c)
                idx += 1

    def parse_number():
        nonlocal idx
        start = idx
        if text[idx] == '-':
            idx += 1
            if idx >= n:
                fail("bad number")
        if idx >= n:
            fail("bad number")
        c = text[idx]
        if c == '0':
            idx += 1
            if idx < n and '0' <= text[idx] <= '9':
                fail("leading zero")
        elif '1' <= c <= '9':
            idx += 1
            while idx < n and '0' <= text[idx] <= '9':
                idx += 1
        else:
            fail("bad number")
        is_float = False
        if idx < n and text[idx] == '.':
            is_float = True
            idx += 1
            if idx >= n or not ('0' <= text[idx] <= '9'):
                fail("bad fraction")
            while idx < n and '0' <= text[idx] <= '9':
                idx += 1
        if idx < n and text[idx] in 'eE':
            is_float = True
            idx += 1
            if idx < n and text[idx] in '+-':
                idx += 1
            if idx >= n or not ('0' <= text[idx] <= '9'):
                fail("bad exponent")
            while idx < n and '0' <= text[idx] <= '9':
                idx += 1
        num_str = text[start:idx]
        try:
            if is_float:
                return float(num_str)
            else:
                return int(num_str)
        except Exception:
            fail("number conversion")

    def parse_true():
        nonlocal idx
        if text.startswith("true", idx):
            idx += 4
            return True
        fail("bad literal")

    def parse_false():
        nonlocal idx
        if text.startswith("false", idx):
            idx += 5
            return False
        fail("bad literal")

    def parse_null():
        nonlocal idx
        if text.startswith("null", idx):
            idx += 4
            return None
        fail("bad literal")

    try:
        skip_ws()
        if idx >= n:
            return None
        val = parse_value()
        skip_ws()
        if idx != n:
            return None
        return val
    except (ValueError, IndexError):
        return None
    except RecursionError:
        return None
