class _ParseError(Exception):
    pass


class _Frame:
    __slots__ = ("kind", "value", "state", "key")

    def __init__(self, kind, value, state):
        self.kind = kind
        self.value = value
        self.state = state
        self.key = None


_BACKSLASH = chr(92)
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_ESCAPE_CHARS = {
    '"': '"',
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


def parse(text: str):
    if not isinstance(text, str):
        return None

    n = len(text)
    i = 0
    stack = []
    root = None

    def fail():
        raise _ParseError()

    def skip_ws():
        nonlocal i
        while i < n:
            ch = text[i]
            if ch == " " or ch == "\t" or ch == "\n" or ch == "\r":
                i += 1
            else:
                break

    def attach(value):
        nonlocal root
        if not stack:
            root = value
            return
        frame = stack[-1]
        if frame.kind == "array":
            frame.value.append(value)
        else:
            frame.value[frame.key] = value
        frame.state = "comma_or_end"

    def close_container():
        frame = stack.pop()
        attach(frame.value)

    def parse_string():
        nonlocal i
        i += 1
        out = []

        while True:
            if i >= n:
                fail()

            ch = text[i]

            if ch == '"':
                i += 1
                break

            if ch == _BACKSLASH:
                i += 1
                if i >= n:
                    fail()

                esc = text[i]
                i += 1

                if esc == "u":
                    if i + 4 > n:
                        fail()

                    hex_part = text[i:i + 4]
                    for c in hex_part:
                        if c not in _HEX_DIGITS:
                            fail()

                    cp = int(hex_part, 16)
                    i += 4

                    if 0xD800 <= cp <= 0xDBFF:
                        if i + 6 <= n and text[i] == _BACKSLASH and text[i + 1] == "u":
                            save = i
                            i += 2

                            low_hex = text[i:i + 4]
                            for c in low_hex:
                                if c not in _HEX_DIGITS:
                                    fail()

                            low = int(low_hex, 16)
                            i += 4

                            if 0xDC00 <= low <= 0xDFFF:
                                cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)
                                out.append(chr(cp))
                            else:
                                i = save
                                out.append(chr(cp))
                        else:
                            out.append(chr(cp))
                    else:
                        out.append(chr(cp))

                elif esc == '"':
                    out.append('"')
                elif esc == _BACKSLASH:
                    out.append(_BACKSLASH)
                elif esc in _ESCAPE_CHARS:
                    out.append(_ESCAPE_CHARS[esc])
                else:
                    fail()
            else:
                if ord(ch) < 0x20:
                    fail()
                out.append(ch)
                i += 1

        return "".join(out)

    def parse_number():
        nonlocal i

        start = i
        negative = False

        if text[i] == "-":
            negative = True
            i += 1

        if i >= n:
            fail()

        int_start = i
        ch = text[i]

        if ch == "0":
            i += 1
            if i < n and "0" <= text[i] <= "9":
                fail()
        elif "1" <= ch <= "9":
            i += 1
            while i < n and "0" <= text[i] <= "9":
                i += 1
        else:
            fail()

        int_end = i
        is_float = False

        if i < n and text[i] == ".":
            is_float = True
            i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                fail()
            while i < n and "0" <= text[i] <= "9":
                i += 1

        if i < n and (text[i] == "e" or text[i] == "E"):
            is_float = True
            i += 1
            if i < n and (text[i] == "+" or text[i] == "-"):
                i += 1
            if i >= n or not ("0" <= text[i] <= "9"):
                fail()
            while i < n and "0" <= text[i] <= "9":
                i += 1

        if is_float:
            try:
                return float(text[start:i])
            except ValueError:
                fail()

        value = 0
        for digit in text[int_start:int_end]:
            value = value * 10 + (ord(digit) - 48)

        return -value if negative else value

    def expect_literal(lit, value):
        nonlocal i
        if text.startswith(lit, i):
            i += len(lit)
            attach(value)
        else:
            fail()

    def parse_value():
        nonlocal i

        skip_ws()
        if i >= n:
            fail()

        ch = text[i]

        if ch == "{":
            i += 1
            stack.append(_Frame("object", {}, "key_or_end"))
        elif ch == "[":
            i += 1
            stack.append(_Frame("array", [], "value_or_end"))
        elif ch == '"':
            attach(parse_string())
        elif ch == "t":
            expect_literal("true", True)
        elif ch == "f":
            expect_literal("false", False)
        elif ch == "n":
            expect_literal("null", None)
        elif ch == "-" or ("0" <= ch <= "9"):
            attach(parse_number())
        else:
            fail()

    def parse_key():
        if i >= n or text[i] != '"':
            fail()

        key = parse_string()
        frame = stack[-1]
        frame.key = key
        frame.state = "colon"

    try:
        parse_value()

        while stack:
            frame = stack[-1]
            skip_ws()

            if i >= n:
                fail()

            ch = text[i]

            if frame.kind == "array":
                state = frame.state

                if state == "value_or_end":
                    if ch == "]":
                        close_container()
                    else:
                        parse_value()
                elif state == "value":
                    parse_value()
                elif state == "comma_or_end":
                    if ch == ",":
                        i += 1
                        frame.state = "value"
                    elif ch == "]":
                        close_container()
                    else:
                        fail()
            else:
                state = frame.state

                if state == "key_or_end":
                    if ch == "}":
                        close_container()
                    else:
                        parse_key()
                elif state == "key":
                    parse_key()
                elif state == "colon":
                    if ch != ":":
                        fail()
                    i += 1
                    frame.state = "value"
                elif state == "value":
                    parse_value()
                elif state == "comma_or_end":
                    if ch == ",":
                        i += 1
                        frame.state = "key"
                    elif ch == "}":
                        close_container()
                    else:
                        fail()

        skip_ws()
        if i != n:
            fail()

        return root
    except _ParseError:
        return None
