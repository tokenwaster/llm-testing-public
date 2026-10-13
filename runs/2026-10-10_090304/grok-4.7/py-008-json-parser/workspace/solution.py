def parse(text: str):
    if not isinstance(text, str):
        return None

    n = len(text)
    i = 0

    def skip_ws():
        nonlocal i
        while i < n and text[i] in " \t\n\r":
            i += 1

    def parse_value():
        nonlocal i
        skip_ws()
        if i >= n:
            raise ValueError("eof")
        c = text[i]
        if c == "{":
            return parse_object()
        if c == "[":
            return parse_array()
        if c == '"':
            return parse_string()
        if c == "t":
            return parse_lit("true", True)
        if c == "f":
            return parse_lit("false", False)
        if c == "n":
            return parse_lit("null", None)
        if c == "-" or "0" <= c <= "9":
            return parse_number()
        raise ValueError("bad value")

    def parse_lit(lit, value):
        nonlocal i
        end = i + len(lit)
        if text[i:end] != lit:
            raise ValueError("bad literal")
        i = end
        return value

    def parse_object():
        nonlocal i
        i += 1
        skip_ws()
        obj = {}
        if i < n and text[i] == "}":
            i += 1
            return obj
        while True:
            skip_ws()
            if i >= n or text[i] != '"':
                raise ValueError("bad key")
            key = parse_string()
            skip_ws()
            if i >= n or text[i] != ":":
                raise ValueError("missing colon")
            i += 1
            obj[key] = parse_value()
            skip_ws()
            if i >= n:
                raise ValueError("unterminated object")
            if text[i] == "}":
                i += 1
                return obj
            if text[i] != ",":
                raise ValueError("missing comma")
            i += 1

    def parse_array():
        nonlocal i
        i += 1
        skip_ws()
        arr = []
        if i < n and text[i] == "]":
            i += 1
            return arr
        while True:
            arr.append(parse_value())
            skip_ws()
            if i >= n:
                raise ValueError("unterminated array")
            if text[i] == "]":
                i += 1
                return arr
            if text[i] != ",":
                raise ValueError("missing comma")
            i += 1

    def read_hex4():
        nonlocal i
        if i + 4 > n:
            raise ValueError("bad unicode")
        hexpart = text[i:i + 4]
        i += 4
        return int(hexpart, 16)

    def parse_unicode_escape():
        nonlocal i
        cp = read_hex4()
        if (
            0xD800 <= cp <= 0xDBFF
            and i + 6 <= n
            and text[i] == "\\"
            and text[i + 1] == "u"
        ):
            try:
                cp2 = int(text[i + 2:i + 6], 16)
            except ValueError:
                cp2 = None
            if cp2 is not None and 0xDC00 <= cp2 <= 0xDFFF:
                i += 6
                cp = 0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)
        return chr(cp)

    def parse_string():
        nonlocal i
        i += 1
        chars = []
        while i < n:
            c = text[i]
            if c == '"':
                i += 1
                return "".join(chars)
            if c == "\\":
                i += 1
                if i >= n:
                    raise ValueError("bad escape")
                esc = text[i]
                i += 1
                if esc == '"':
                    chars.append('"')
                elif esc == "\\":
                    chars.append("\\")
                elif esc == "/":
                    chars.append("/")
                elif esc == "b":
                    chars.append("\b")
                elif esc == "f":
                    chars.append("\f")
                elif esc == "n":
                    chars.append("\n")
                elif esc == "r":
                    chars.append("\r")
                elif esc == "t":
                    chars.append("\t")
                elif esc == "u":
                    chars.append(parse_unicode_escape())
                else:
                    raise ValueError("bad escape")
            elif ord(c) < 0x20:
                raise ValueError("control char")
            else:
                chars.append(c)
                i += 1
        raise ValueError("unterminated string")

    def parse_number():
        nonlocal i
        start = i
        if text[i] == "-":
            i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                raise ValueError("bad number")
        if text[i] == "0":
            i += 1
        else:
            if i >= n or not ("0" <= text[i] <= "9"):
                raise ValueError("bad number")
            while i < n and "0" <= text[i] <= "9":
                i += 1
        is_float = False
        if i < n and text[i] == ".":
            is_float = True
            i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                raise ValueError("bad fraction")
            while i < n and "0" <= text[i] <= "9":
                i += 1
        if i < n and text[i] in "eE":
            is_float = True
            i += 1
            if i < n and text[i] in "+-":
                i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                raise ValueError("bad exponent")
            while i < n and "0" <= text[i] <= "9":
                i += 1
        lexeme = text[start:i]
        if is_float:
            return float(lexeme)
        return int(lexeme)

    try:
        value = parse_value()
        skip_ws()
        if i != n:
            return None
        return value
    except Exception:
        return None
