def parse(text: str):
    if not isinstance(text, str):
        return None
    n = len(text)
    pos = 0
    FAIL = object()
    HEX = set("0123456789abcdefABCDEF")

    def skip_ws():
        nonlocal pos
        while pos < n and text[pos] in " \t\n\r":
            pos += 1

    def parse_string():
        nonlocal pos
        # assumes text[pos] == '"'
        pos += 1
        parts = []
        while True:
            if pos >= n:
                return FAIL
            ch = text[pos]
            if ch == '"':
                pos += 1
                return "".join(parts)
            elif ch == "\\":
                pos += 1
                if pos >= n:
                    return FAIL
                esc = text[pos]
                if esc == '"':
                    parts.append('"')
                    pos += 1
                elif esc == "\\":
                    parts.append("\\")
                    pos += 1
                elif esc == "/":
                    parts.append("/")
                    pos += 1
                elif esc == "b":
                    parts.append("\b")
                    pos += 1
                elif esc == "f":
                    parts.append("\f")
                    pos += 1
                elif esc == "n":
                    parts.append("\n")
                    pos += 1
                elif esc == "r":
                    parts.append("\r")
                    pos += 1
                elif esc == "t":
                    parts.append("\t")
                    pos += 1
                elif esc == "u":
                    if pos + 4 >= n:
                        return FAIL
                    h = text[pos + 1:pos + 5]
                    if len(h) != 4:
                        return FAIL
                    for c in h:
                        if c not in HEX:
                            return FAIL
                    code = int(h, 16)
                    pos += 5
                    if 0xD800 <= code <= 0xDBFF:
                        if pos + 5 < n + 1 and pos + 6 <= n and text[pos] == "\\" and text[pos + 1] == "u":
                            h2 = text[pos + 2:pos + 6]
                            ok = len(h2) == 4
                            if ok:
                                for c in h2:
                                    if c not in HEX:
                                        ok = False
                                        break
                            if ok:
                                code2 = int(h2, 16)
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    full = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                    parts.append(chr(full))
                                    pos += 6
                                    continue
                        parts.append(chr(code))
                    else:
                        parts.append(chr(code))
                else:
                    return FAIL
            else:
                if ord(ch) <= 0x1F:
                    return FAIL
                parts.append(ch)
                pos += 1

    def parse_number():
        nonlocal pos
        start = pos
        if pos < n and text[pos] == "-":
            pos += 1
        if pos >= n:
            return FAIL
        ch = text[pos]
        if ch == "0":
            pos += 1
            if pos < n and "0" <= text[pos] <= "9":
                return FAIL
        elif "1" <= ch <= "9":
            pos += 1
            while pos < n and "0" <= text[pos] <= "9":
                pos += 1
        else:
            return FAIL
        is_float = False
        if pos < n and text[pos] == ".":
            is_float = True
            pos += 1
            if pos >= n or not ("0" <= text[pos] <= "9"):
                return FAIL
            while pos < n and "0" <= text[pos] <= "9":
                pos += 1
        if pos < n and (text[pos] == "e" or text[pos] == "E"):
            is_float = True
            pos += 1
            if pos < n and (text[pos] == "+" or text[pos] == "-"):
                pos += 1
            if pos >= n or not ("0" <= text[pos] <= "9"):
                return FAIL
            while pos < n and "0" <= text[pos] <= "9":
                pos += 1
        num_str = text[start:pos]
        try:
            if is_float:
                return float(num_str)
            else:
                return int(num_str)
        except Exception:
            return FAIL

    def parse_literal():
        nonlocal pos
        c = text[pos]
        if c == "t":
            if text[pos:pos + 4] == "true":
                pos += 4
                return True
            return FAIL
        elif c == "f":
            if text[pos:pos + 5] == "false":
                pos += 5
                return False
            return FAIL
        elif c == "n":
            if text[pos:pos + 4] == "null":
                pos += 4
                return None
            return FAIL
        else:
            return FAIL

    def parse_value():
        nonlocal pos
        skip_ws()
        if pos >= n:
            return FAIL
        ch = text[pos]
        if ch == '"':
            return parse_string()
        elif ch == "{":
            return parse_object()
        elif ch == "[":
            return parse_array()
        elif ch == "t" or ch == "f" or ch == "n":
            return parse_literal()
        elif ch == "-" or ("0" <= ch <= "9"):
            return parse_number()
        else:
            return FAIL

    def parse_array():
        nonlocal pos
        pos += 1
        skip_ws()
        if pos < n and text[pos] == "]":
            pos += 1
            return []
        arr = []
        while True:
            skip_ws()
            if pos >= n:
                return FAIL
            v = parse_value()
            if v is FAIL:
                return FAIL
            arr.append(v)
            skip_ws()
            if pos >= n:
                return FAIL
            if text[pos] == ",":
                pos += 1
                skip_ws()
                if pos < n and text[pos] == "]":
                    return FAIL
                if pos >= n:
                    return FAIL
                continue
            elif text[pos] == "]":
                pos += 1
                return arr
            else:
                return FAIL

    def parse_object():
        nonlocal pos
        pos += 1
        skip_ws()
        if pos < n and text[pos] == "}":
            pos += 1
            return {}
        obj = {}
        while True:
            skip_ws()
            if pos >= n:
                return FAIL
            if text[pos] != '"':
                return FAIL
            k = parse_string()
            if k is FAIL:
                return FAIL
            skip_ws()
            if pos >= n or text[pos] != ":":
                return FAIL
            pos += 1
            skip_ws()
            if pos >= n:
                return FAIL
            v = parse_value()
            if v is FAIL:
                return FAIL
            obj[k] = v
            skip_ws()
            if pos >= n:
                return FAIL
            if text[pos] == ",":
                pos += 1
                skip_ws()
                if pos < n and text[pos] == "}":
                    return FAIL
                if pos >= n:
                    return FAIL
                continue
            elif text[pos] == "}":
                pos += 1
                return obj
            else:
                return FAIL

    try:
        skip_ws()
        if pos >= n:
            return None
        val = parse_value()
        if val is FAIL:
            return None
        skip_ws()
        if pos != n:
            return None
        return val
    except RecursionError:
        return None
    except Exception:
        return None
