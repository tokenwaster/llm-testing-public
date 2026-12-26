class _ParseError(Exception):
    pass


def parse(text: str):
    if not isinstance(text, str):
        return None

    n = len(text)
    i = 0
    stack = []
    result = None
    root_done = False

    WS = " \t\n\r"
    HEX = set("0123456789abcdefABCDEF")
    ESCAPES = {
        '"': '"',
        "\\": "\\",
        "/": "/",
        "b": "\b",
        "f": "\f",
        "n": "\n",
        "r": "\r",
        "t": "\t",
    }

    def skip_ws():
        nonlocal i
        while i < n and text[i] in WS:
            i += 1

    def is_digit(ch):
        return "0" <= ch <= "9"

    def parse_string():
        nonlocal i
        i += 1  # opening quote
        out = []
        while True:
            if i >= n:
                raise _ParseError
            ch = text[i]
            if ch == '"':
                i += 1
                return "".join(out)
            if ch == "\\":
                i += 1
                if i >= n:
                    raise _ParseError
                e = text[i]
                if e in ESCAPES:
                    out.append(ESCAPES[e])
                    i += 1
                elif e == "u":
                    i += 1
                    if i + 4 > n:
                        raise _ParseError
                    h = text[i:i + 4]
                    if any(c not in HEX for c in h):
                        raise _ParseError
                    code = int(h, 16)
                    i += 4
                    if (
                        0xD800 <= code <= 0xDBFF
                        and text.startswith("\\u", i)
                        and i + 6 <= n
                    ):
                        low_h = text[i + 2:i + 6]
                        if len(low_h) == 4 and all(c in HEX for c in low_h):
                            low = int(low_h, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                                out.append(chr(code))
                                i += 6
                                continue
                    out.append(chr(code))
                else:
                    raise _ParseError
            else:
                if ord(ch) < 0x20:
                    raise _ParseError
                out.append(ch)
                i += 1

    def parse_number():
        nonlocal i
        start = i
        if text[i] == "-":
            i += 1
        if i >= n or not is_digit(text[i]):
            raise _ParseError
        if text[i] == "0":
            i += 1
            if i < n and is_digit(text[i]):
                raise _ParseError
        else:
            while i < n and is_digit(text[i]):
                i += 1
        is_float = False
        if i < n and text[i] == ".":
            is_float = True
            i += 1
            if i >= n or not is_digit(text[i]):
                raise _ParseError
            while i < n and is_digit(text[i]):
                i += 1
        if i < n and text[i] in "eE":
            is_float = True
            i += 1
            if i < n and text[i] in "+-":
                i += 1
            if i >= n or not is_digit(text[i]):
                raise _ParseError
            while i < n and is_digit(text[i]):
                i += 1
        num = text[start:i]
        if is_float:
            return float(num)
        neg = num[0] == "-"
        digits = num[1:] if neg else num
        value = 0
        for ch in digits:
            value = value * 10 + (ord(ch) - 48)
        return -value if neg else value

    def add_value(value):
        nonlocal result, root_done
        if stack:
            top = stack[-1]
            if top["type"] == "obj":
                if top["state"] != "value" or top["key"] is None:
                    raise _ParseError
                top["data"][top["key"]] = value
                top["key"] = None
                top["state"] = "after"
            else:
                if top["state"] != "value":
                    raise _ParseError
                top["data"].append(value)
                top["state"] = "after"
        else:
            if root_done:
                raise _ParseError
            result = value
            root_done = True
            skip_ws()
            if i != n:
                raise _ParseError

    try:
        skip_ws()
        if i == n:
            raise _ParseError

        while True:
            if i >= n:
                raise _ParseError
            c = text[i]

            if c in WS:
                skip_ws()
                continue

            if c == "{":
                if root_done:
                    raise _ParseError
                if stack and stack[-1]["state"] != "value":
                    raise _ParseError
                stack.append({"type": "obj", "data": {}, "state": "key", "key": None})
                i += 1
                skip_ws()
                continue

            if c == "[":
                if root_done:
                    raise _ParseError
                if stack and stack[-1]["state"] != "value":
                    raise _ParseError
                stack.append({"type": "arr", "data": [], "state": "value"})
                i += 1
                skip_ws()
                continue

            if c == "}":
                if not stack or stack[-1]["type"] != "obj":
                    raise _ParseError
                frame = stack[-1]
                if not (
                    frame["state"] == "after"
                    or (frame["state"] == "key" and len(frame["data"]) == 0)
                ):
                    raise _ParseError
                value = frame["data"]
                stack.pop()
                i += 1
                skip_ws()
                add_value(value)
                if not stack:
                    break
                continue

            if c == "]":
                if not stack or stack[-1]["type"] != "arr":
                    raise _ParseError
                frame = stack[-1]
                if not (
                    frame["state"] == "after"
                    or (frame["state"] == "value" and len(frame["data"]) == 0)
                ):
                    raise _ParseError
                value = frame["data"]
                stack.pop()
                i += 1
                skip_ws()
                add_value(value)
                if not stack:
                    break
                continue

            if c == '"':
                s = parse_string()
                skip_ws()
                if stack and stack[-1]["type"] == "obj" and stack[-1]["state"] == "key":
                    frame = stack[-1]
                    frame["key"] = s
                    frame["state"] = "colon"
                else:
                    add_value(s)
                    if not stack:
                        break
                continue

            if c == ":":
                if not stack or stack[-1]["type"] != "obj" or stack[-1]["state"] != "colon":
                    raise _ParseError
                stack[-1]["state"] = "value"
                i += 1
                skip_ws()
                continue

            if c == ",":
                if not stack:
                    raise _ParseError
                top = stack[-1]
                if top["type"] == "obj" and top["state"] == "after":
                    top["state"] = "key"
                    i += 1
                    skip_ws()
                    continue
                if top["type"] == "arr" and top["state"] == "after":
                    top["state"] = "value"
                    i += 1
                    skip_ws()
                    continue
                raise _ParseError

            if c == "t":
                if not text.startswith("true", i):
                    raise _ParseError
                i += 4
                skip_ws()
                add_value(True)
                if not stack:
                    break
                continue

            if c == "f":
                if not text.startswith("false", i):
                    raise _ParseError
                i += 5
                skip_ws()
                add_value(False)
                if not stack:
                    break
                continue

            if c == "n":
                if not text.startswith("null", i):
                    raise _ParseError
                i += 4
                skip_ws()
                add_value(None)
                if not stack:
                    break
                continue

            if c == "-" or is_digit(c):
                value = parse_number()
                skip_ws()
                add_value(value)
                if not stack:
                    break
                continue

            raise _ParseError

        return result
    except Exception:
        return None
