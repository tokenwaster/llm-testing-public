def parse(text: str):
    n = len(text)
    i = 0

    def skip_ws():
        nonlocal i
        while i < n and text[i].isspace():
            i += 1

    def parse_string():
        nonlocal i
        if i >= n or text[i] != '"':
            return None
        i += 1
        out = []
        while i < n:
            c = text[i]
            if c == '"':
                i += 1
                break
            if c == '\\':
                if i + 1 >= n:
                    return None
                nxt = text[i + 1]
                if nxt == '"':
                    out.append('"')
                    i += 2
                    continue
                if nxt == '\\':
                    out.append('\\')
                    i += 2
                    continue
                if nxt == '/':
                    out.append('/')
                    i += 2
                    continue
                if nxt == 'u':
                    if i + 6 > n:
                        return None
                    hex_digits = text[i + 2:i + 6]
                    if len(hex_digits) != 4:
                        return None
                    ok = True
                    for ch in hex_digits:
                        if ch not in '0123456789abcdefABCDEF':
                            ok = False
                            break
                    if not ok:
                        return None
                    code = int(hex_digits, 16)
                    out.append(chr(code))
                    i += 6
                    continue
                mapping = {
                    'b': 8,
                    'f': 12,
                    'n': 10,
                    'r': 13,
                    't': 9,
                }
                if nxt in mapping:
                    out.append(chr(mapping[nxt]))
                    i += 2
                    continue
                return None
            out.append(c)
            i += 1
        return ''.join(out)

    def parse_value():
        nonlocal i
        skip_ws()
        if i >= n:
            return None
        c = text[i]
        if c == '[':
            return parse_array()
        if c == '{':
            return parse_object()
        if c == '"':
            return parse_string()
        if c == 't' and text.startswith('true', i):
            i += 4
            return True
        if c == 'f' and text.startswith('false', i):
            i += 5
            return False
        if c == 'n' and text.startswith('null', i):
            i += 4
            return None
        return parse_number()

    def parse_array():
        nonlocal i
        skip_ws()
        if i >= n or text[i] != '[':
            return None
        i += 1
        arr = []
        skip_ws()
        if i < n and text[i] == ']':
            i += 1
            return arr
        while True:
            val = parse_value()
            if val is None:
                return None
            arr.append(val)
            skip_ws()
            if i >= n:
                return None
            if text[i] == ']':
                i += 1
                break
            if text[i] == ',':
                i += 1
                continue
            return None
        return arr

    def parse_number():
        nonlocal i
        start = i
        if i < n and text[i] == '-':
            i += 1
        digits_start = i
        while i < n and text[i].isdigit():
            i += 1
        if i == digits_start:
            return None
        if i - digits_start > 1 and text[digits_start] == '0':
            return None
        if i < n and text[i] == '.':
            i += 1
            while i < n and text[i].isdigit():
                i += 1
        if i < n and (text[i] == 'e' or text[i] == 'E'):
            i += 1
            if i < n and (text[i] == '-' or text[i] == '+'):
                i += 1
            while i < n and text[i].isdigit():
                i += 1
        num_str = text[start:i]
        if num_str == '':
            return None
        if '.' in num_str or 'e' in num_str.lower():
            return float(num_str)
        else:
            if num_str.startswith('0') and len(num_str) > 1:
                return None
            return int(num_str)

    def parse_object():
        nonlocal i
        skip_ws()
        if i >= n or text[i] != '{':
            return None
        i += 1
        obj = {}
        while True:
            skip_ws()
            if i >= n:
                return None
            if text[i] == '}':
                i += 1
                break
            if text[i] != '"':
                return None
            key = parse_string()
            if key is None:
                return None
            skip_ws()
            if i >= n or text[i] != ':':
                return None
            i += 1
            value = parse_value()
            if value is None:
                return None
            obj[key] = value
            skip_ws()
            if i >= n:
                return None
            if text[i] == ',':
                i += 1
                continue
            if text[i] == '}':
                i += 1
                break
            return None
        return obj

    result = parse_value()
    skip_ws()
    if i != n:
        return None
    return result
