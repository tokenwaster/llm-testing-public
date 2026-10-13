def parse(text: str):
    invalid = object()
    i = 0
    n = len(text)

    def whitespace():
        nonlocal i
        while i < n and text[i] in " \t\n\r":
            i += 1

    def string():
        nonlocal i
        if i >= n or text[i] != '"':
            return invalid
        i += 1
        result = []

        while i < n:
            char = text[i]
            i += 1

            if char == '"':
                return "".join(result)
            if ord(char) < 0x20:
                return invalid
            if char != "\\":
                result.append(char)
                continue
            if i >= n:
                return invalid

            escape = text[i]
            i += 1
            simple = {
                '"': '"',
                "\\": "\\",
                "/": "/",
                "b": "\b",
                "f": "\f",
                "n": "\n",
                "r": "\r",
                "t": "\t",
            }
            if escape in simple:
                result.append(simple[escape])
            elif escape == "u":
                if i + 4 > n:
                    return invalid
                digits = text[i:i + 4]
                if any(c not in "0123456789abcdefABCDEF" for c in digits):
                    return invalid
                code = int(digits, 16)
                i += 4

                if 0xD800 <= code <= 0xDBFF:
                    if text[i:i + 2] == "\\u" and i + 6 <= n:
                        low_digits = text[i + 2:i + 6]
                        if all(c in "0123456789abcdefABCDEF" for c in low_digits):
                            low = int(low_digits, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                i += 6
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                result.append(chr(code))
            else:
                return invalid

        return invalid

    def number():
        nonlocal i
        start = i

        if i < n and text[i] == "-":
            i += 1
            if i >= n:
                return invalid

        if i < n and text[i] == "0":
            i += 1
            if i < n and text[i].isdigit():
                return invalid
        elif i < n and "1" <= text[i] <= "9":
            i += 1
            while i < n and "0" <= text[i] <= "9":
                i += 1
        else:
            return invalid

        is_float = False
        if i < n and text[i] == ".":
            is_float = True
            i += 1
            fraction_start = i
            while i < n and "0" <= text[i] <= "9":
                i += 1
            if i == fraction_start:
                return invalid

        if i < n and text[i] in "eE":
            is_float = True
            i += 1
            if i < n and text[i] in "+-":
                i += 1
            exponent_start = i
            while i < n and "0" <= text[i] <= "9":
                i += 1
            if i == exponent_start:
                return invalid

        token = text[start:i]
        try:
            return float(token) if is_float else int(token)
        except ValueError:
            return invalid

    def value():
        nonlocal i
        whitespace()
        if i >= n:
            return invalid

        char = text[i]
        if char == '"':
            return string()

        if char == "{":
            i += 1
            result = {}
            whitespace()
            if i < n and text[i] == "}":
                i += 1
                return result

            while True:
                whitespace()
                key = string()
                if key is invalid:
                    return invalid
                whitespace()
                if i >= n or text[i] != ":":
                    return invalid
                i += 1
                item = value()
                if item is invalid:
                    return invalid
                result[key] = item
                whitespace()
                if i >= n:
                    return invalid
                if text[i] == "}":
                    i += 1
                    return result
                if text[i] != ",":
                    return invalid
                i += 1

        if char == "[":
            i += 1
            result = []
            whitespace()
            if i < n and text[i] == "]":
                i += 1
                return result

            while True:
                item = value()
                if item is invalid:
                    return invalid
                result.append(item)
                whitespace()
                if i >= n:
                    return invalid
                if text[i] == "]":
                    i += 1
                    return result
                if text[i] != ",":
                    return invalid
                i += 1

        if char == "t" and text[i:i + 4] == "true":
            i += 4
            return True
        if char == "f" and text[i:i + 5] == "false":
            i += 5
            return False
        if char == "n" and text[i:i + 4] == "null":
            i += 4
            return None
        if char == "-" or "0" <= char <= "9":
            return number()

        return invalid

    result = value()
    if result is invalid:
        return None
    whitespace()
    if i != n:
        return None
    return result
