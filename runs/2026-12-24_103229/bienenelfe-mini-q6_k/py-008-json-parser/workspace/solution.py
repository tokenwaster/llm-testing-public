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
            raise ValueError("expected string")
        i += 1
        result = []
        while i < n:
            ch = text[i]
            if ch == '"':
                i += 1
                break
            if ch == '\\':
                i += 1
                if i >= n:
                    raise ValueError("unterminated string escape")
                esc = text[i]
                if esc == 'u':
                    if i + 5 > n:
                        raise ValueError("invalid unicode escape")
                    hex_digits = text[i+1:i+5]
                    i += 5
                    try:
                        val = int(hex_digits, 16)
                    except ValueError:
                        raise ValueError("invalid unicode escape")
                    result.append(chr(val))
                else:
                    mapping = {
                        '"': '"',
                        '\\': '\\',
                        '/': '/',
                        'b': '\b',
                        'f': '\f',
                        'n': '\n',
                        'r': '\r',
                        't': '\t'
                    }
                    if esc in mapping:
                        result.append(mapping[esc])
                    else:
                        raise ValueError("invalid escape")
                    i += 1
            else:
                result.append(ch)
                i += 1
        raise ValueError("unterminated string")

    def parse_object():
        nonlocal i
        i += 1  # skip '{'
        obj = {}
        skip_ws()
        if i < n and text[i] == '}':
            i += 1
            return obj
        while True:
            skip_ws()
            if i >= n or text[i] != '"':
                raise ValueError("invalid object key")
            key = parse_string()
            skip_ws()
            if i >= n or text[i] != ':':
                raise ValueError("missing colon")
            i += 1  # skip ':'
            value = parse_value()
            obj[key] = value
            skip_ws()
            if i < n and text[i] == ',':
                i += 1
                continue
            elif i < n and text[i] == '}':
                i += 1
                break
            else:
                raise ValueError("expected comma or '}'")
        return obj

    def parse_array():
        nonlocal i
        i += 1  # skip '['
        arr = []
        skip_ws()
        if i < n and text[i] == ']':
            i += 1
            return arr
        while True:
            value = parse_value()
            arr.append(value)
            skip_ws()
            if i < n and text[i] == ',':
                i += 1
                continue
            elif i < n and text[i] == ']':
                i += 1
                break
            else:
                raise ValueError("expected comma or ']'")
        return arr

    def parse_value():
        nonlocal i
        skip_ws()
        c = text[i] if i < n else ''
        if c == '"':
            return parse_string()
        if c == '{':
            return parse_object()
        if c == '[':
            return parse_array()
        if c == 't':
            if text.startswith('true', i):
                i += 4
                return True
            else:
                raise ValueError("invalid true")
        if c == 'f':
            if text.startswith('false', i):
                i += 5
                return False
            else:
                raise ValueError("invalid false")
        if c == 'n':
            if text.startswith('null', i):
                i += 4
                return None
            else:
                raise ValueError("invalid null")
        num_chars = []
        while i < n:
            ch = text[i]
            if ch.isdigit():
                num_chars.append(ch)
                i += 1
                continue
            if ch in '+-' and len(num_chars) == 0:
                num_chars.append(ch)
                i += 1
                continue
            if ch in '.eE':
                num_chars.append(ch)
                i += 1
                continue
            break
        if not num_chars:
            raise ValueError("invalid number")
        num_str = ''.join(num_chars)
        return parse_number_value(num_str)

    def parse_number_value(num_str):
        if '.' not in num_str and 'e' not in num_str and 'E' not in num_str:
            s = num_str
            if s[0] in '+-':
                s = s[1:]
            if s and s[0] == '0' and len(s) > 1:
                return None
            try:
                return int(num_str)
            except ValueError:
                return None
        else:
            idx = len(num_str)
            for ch in ('.', 'e', 'E'):
                pos = num_str.find(ch)
                if pos != -1 and pos < idx:
                    idx = pos
            int_part = num_str[:idx] if idx != -1 else num_str
            check = int_part
            if check and check[0] in '+-':
                check = check[1:]
            if check and check[0] == '0' and len(check) > 1:
                return None
            try:
                return float(num_str)
            except ValueError:
                return None

    try:
        value = parse_value()
        skip_ws()
        if i != n:
            return None
        return value
    except Exception:
        return None
