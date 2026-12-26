def parse(text):
    if not isinstance(text, str):
        return None
    i = 0
    n = len(text)

    def skip_ws(i):
        while i < n and text[i] in ' \t\n\r':
            i += 1
        return i

    def parse_value(i):
        i = skip_ws(i)
        if i >= n:
            raise ValueError
        c = text[i]
        if c == '{':
            return parse_object(i)
        if c == '[':
            return parse_array(i)
        if c == '"':
            return parse_string(i)
        if c == 't':
            if text[i:i+4] == 'true':
                return True, i+4
            raise ValueError
        if c == 'f':
            if text[i:i+5] == 'false':
                return False, i+5
            raise ValueError
        if c == 'n':
            if text[i:i+4] == 'null':
                return None, i+4
            raise ValueError
        if c == '-' or ('0' <= c <= '9'):
            return parse_number(i)
        raise ValueError

    def parse_string(i):
        # text[i] == '"'
        i += 1
        out = []
        while i < n:
            c = text[i]
            if c == '"':
                return ''.join(out), i+1
            if c == '\\':
                i += 1
                if i >= n:
                    raise ValueError
                e = text[i]
                if e == '"':
                    out.append('"'); i += 1
                elif e == '\\':
                    out.append('\\'); i += 1
                elif e == '/':
                    out.append('/'); i += 1
                elif e == 'b':
                    out.append('\b'); i += 1
                elif e == 'f':
                    out.append('\f'); i += 1
                elif e == 'n':
                    out.append('\n'); i += 1
                elif e == 'r':
                    out.append('\r'); i += 1
                elif e == 't':
                    out.append('\t'); i += 1
                elif e == 'u':
                    if i + 5 > n:
                        raise ValueError
                    hx = text[i+1:i+5]
                    if len(hx) != 4:
                        raise ValueError
                    for ch in hx:
                        if ch not in '0123456789abcdefABCDEF':
                            raise ValueError
                    cp = int(hx, 16)
                    i += 5
                    if 0xD800 <= cp <= 0xDBFF and i+1 < n and text[i] == '\\' and text[i+1] == 'u':
                        hx2 = text[i+2:i+6]
                        if len(hx2) != 4:
                            raise ValueError
                        for ch in hx2:
                            if ch not in '0123456789abcdefABCDEF':
                                raise ValueError
                        cp2 = int(hx2, 16)
                        if 0xDC00 <= cp2 <= 0xDFFF:
                            cp = 0x10000 + (cp - 0xD800) * 0x400 + (cp2 - 0xDC00)
                            i += 6
                    out.append(chr(cp))
                else:
                    raise ValueError
            elif ord(c) < 0x20:
                raise ValueError
            else:
                out.append(c)
                i += 1
        raise ValueError

    def parse_number(i):
        start = i
        if text[i] == '-':
            i += 1
        if i >= n:
            raise ValueError
        if text[i] == '0':
            i += 1
        elif '1' <= text[i] <= '9':
            i += 1
            while i < n and '0' <= text[i] <= '9':
                i += 1
        else:
            raise ValueError
        is_float = False
        if i < n and text[i] == '.':
            is_float = True
            i += 1
            if i >= n or not ('0' <= text[i] <= '9'):
                raise ValueError
            while i < n and '0' <= text[i] <= '9':
                i += 1
        if i < n and text[i] in 'eE':
            is_float = True
            i += 1
            if i < n and text[i] in '+-':
                i += 1
            if i >= n or not ('0' <= text[i] <= '9'):
                raise ValueError
            while i < n and '0' <= text[i] <= '9':
                i += 1
        s = text[start:i]
        if is_float:
            return float(s), i
        return int(s), i

    def parse_array(i):
        i += 1
        i = skip_ws(i)
        out = []
        if i < n and text[i] == ']':
            return out, i+1
        while True:
            v, i = parse_value(i)
            out.append(v)
            i = skip_ws(i)
            if i >= n:
                raise ValueError
            if text[i] == ',':
                i += 1
                i = skip_ws(i)
                if i < n and text[i] == ']':
                    raise ValueError
            elif text[i] == ']':
                return out, i+1
            else:
                raise ValueError

    def parse_object(i):
        i += 1
        i = skip_ws(i)
        out = {}
        if i < n and text[i] == '}':
            return out, i+1
        while True:
            i = skip_ws(i)
            if i >= n or text[i] != '"':
                raise ValueError
            k, i = parse_string(i)
            i = skip_ws(i)
            if i >= n or text[i] != ':':
                raise ValueError
            i += 1
            v, i = parse_value(i)
            out[k] = v
            i = skip_ws(i)
            if i >= n:
                raise ValueError
            if text[i] == ',':
                i += 1
                i = skip_ws(i)
                if i < n and text[i] == '}':
                    raise ValueError
            elif text[i] == '}':
                return out, i+1
            else:
                raise ValueError

    try:
        value, i = parse_value(i)
        i = skip_ws(i)
        if i != n:
            return None
        return value
    except (ValueError, IndexError):
        return None
