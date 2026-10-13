def parse(text: str):
    if not isinstance(text, str):
        return None

    i = 0
    n = len(text)
    whitespace = " \t\n\r"
    hex_digits = "0123456789abcdefABCDEF"

    def skip_whitespace():
        nonlocal i
        while i < n and text[i] in whitespace:
            i += 1

    def read_unicode_escape():
        nonlocal i
        if i + 4 > n or any(c not in hex_digits for c in text[i:i + 4]):
            raise ValueError
        value = int(text[i:i + 4], 16)
        i += 4
        return value

    def read_string():
        nonlocal i
        i += 1  # Opening quote
        chars = []

        while i < n:
            c = text[i]
            i += 1

            if c == '"':
                return "".join(chars)
            if ord(c) < 0x20:
                raise ValueError
            if c != "\\":
                chars.append(c)
                continue

            if i >= n:
                raise ValueError
            escape = text[i]
            i += 1

            if escape == "u":
                code = read_unicode_escape()
                if (
                    0xD800 <= code <= 0xDBFF
                    and i + 6 <= n
                    and text[i:i + 2] == "\\u"
                    and all(c in hex_digits for c in text[i + 2:i + 6])
                ):
                    low = int(text[i + 2:i + 6], 16)
                    if 0xDC00 <= low <= 0xDFFF:
                        code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        i += 6
                chars.append(chr(code))
            else:
                escapes = {
                    '"': '"', "\\": "\\", "/": "/",
                    "b": "\b", "f": "\f", "n": "\n",
                    "r": "\r", "t": "\t",
                }
                if escape not in escapes:
                    raise ValueError
                chars.append(escapes[escape])

        raise ValueError

    def read_number():
        nonlocal i
        start = i

        if text[i] == "-":
            i += 1
            if i >= n:
                raise ValueError

        if text[i] == "0":
            i += 1
        elif "1" <= text[i] <= "9":
            while i < n and "0" <= text[i] <= "9":
                i += 1
        else:
            raise ValueError

        is_float = False
        if i < n and text[i] == ".":
            is_float = True
            i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                raise ValueError
            while i < n and "0" <= text[i] <= "9":
                i += 1

        if i < n and text[i] in "eE":
            is_float = True
            i += 1
            if i < n and text[i] in "+-":
                i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                raise ValueError
            while i < n and "0" <= text[i] <= "9":
                i += 1

        number = text[start:i]
        return float(number) if is_float else int(number)

    def read_value():
        nonlocal i
        skip_whitespace()
        if i >= n:
            raise ValueError

        c = text[i]
        if c == '"':
            return read_string()
        if c == "{":
            i += 1
            result = {}
            skip_whitespace()
            if i < n and text[i] == "}":
                i += 1
                return result
            while True:
                skip_whitespace()
                if i >= n or text[i] != '"':
                    raise ValueError
                key = read_string()
                skip_whitespace()
                if i >= n or text[i] != ":":
                    raise ValueError
                i += 1
                result[key] = read_value()
                skip_whitespace()
                if i >= n:
                    raise ValueError
                if text[i] == "}":
                    i += 1
                    return result
                if text[i] != ",":
                    raise ValueError
                i += 1
        if c == "[":
            i += 1
            result = []
            skip_whitespace()
            if i < n and text[i] == "]":
                i += 1
                return result
            while True:
                result.append(read_value())
                skip_whitespace()
                if i >= n:
                    raise ValueError
                if text[i] == "]":
                    i += 1
                    return result
                if text[i] != ",":
                    raise ValueError
                i += 1
        if c == "-" or "0" <= c <= "9":
            return read_number()
        for literal, value in (("true", True), ("false", False), ("null", None)):
            if text.startswith(literal, i):
                i += len(literal)
                return value
        raise ValueError

    try:
        result = read_value()
        skip_whitespace()
        return result if i == n else None
    except (ValueError, RecursionError, OverflowError):
        return None
