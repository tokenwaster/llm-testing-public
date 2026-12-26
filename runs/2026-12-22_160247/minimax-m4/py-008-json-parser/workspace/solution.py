_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_DECIMAL_DIGITS = frozenset("0123456789")
_JSON_WHITESPACE = frozenset(" \t\n\r")
_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}
_POWERS_OF_TEN = tuple(10**i for i in range(19))
_MISSING = object()
_FAILURE = object()


def _hex_value(text, index):
    if index + 4 > len(text):
        return _FAILURE
    digits = text[index:index + 4]
    for char in digits:
        if char not in _HEX_DIGITS:
            return _FAILURE
    return int(digits, 16), index + 4


def _parse_string(text, index):
    length = len(text)
    if index >= length or text[index] != '"':
        return _FAILURE, index

    index += 1
    result = []

    while index < length:
        char = text[index]

        if char == '"':
            return "".join(result), index + 1

        if char == "\\":
            index += 1
            if index >= length:
                return _FAILURE, index

            escape = text[index]
            if escape in _ESCAPES:
                result.append(_ESCAPES[escape])
                index += 1
                continue

            if escape != "u":
                return _FAILURE, index

            parsed = _hex_value(text, index + 1)
            if parsed is _FAILURE:
                return _FAILURE, index
            code_point, index = parsed

            if 0xD800 <= code_point <= 0xDBFF:
                if (
                    index + 1 < length
                    and text[index] == "\\"
                    and text[index + 1] == "u"
                ):
                    parsed_low = _hex_value(text, index + 2)
                    if parsed_low is not _FAILURE:
                        low, next_index = parsed_low
                        if 0xDC00 <= low <= 0xDFFF:
                            code_point = (
                                0x10000
                                + ((code_point - 0xD800) << 10)
                                + (low - 0xDC00)
                            )
                            index = next_index

            result.append(chr(code_point))
            continue

        if ord(char) < 0x20:
            return _FAILURE, index

        result.append(char)
        index += 1

    return _FAILURE, index


def _parse_integer(digits, negative):
    value = 0
    for position in range(0, len(digits), 18):
        chunk = digits[position:position + 18]
        value = value * _POWERS_OF_TEN[len(chunk)] + int(chunk)
    return -value if negative else value


def _parse_number(text, index):
    length = len(text)
    start = index

    if index < length and text[index] == "-":
        index += 1

    if index >= length:
        return _FAILURE, index

    integer_start = index
    if text[index] == "0":
        index += 1
        if index < length and text[index] in _DECIMAL_DIGITS:
            return _FAILURE, index
    elif text[index] in _DECIMAL_DIGITS:
        index += 1
        while index < length and text[index] in _DECIMAL_DIGITS:
            index += 1
    else:
        return _FAILURE, index

    integer_end = index
    is_float = False

    if index < length and text[index] == ".":
        is_float = True
        index += 1
        if index >= length or text[index] not in _DECIMAL_DIGITS:
            return _FAILURE, index
        while index < length and text[index] in _DECIMAL_DIGITS:
            index += 1

    if index < length and text[index] in "eE":
        is_float = True
        index += 1
        if index < length and text[index] in "+-":
            index += 1
        if index >= length or text[index] not in _DECIMAL_DIGITS:
            return _FAILURE, index
        while index < length and text[index] in _DECIMAL_DIGITS:
            index += 1

    if is_float:
        try:
            value = float(text[start:index])
        except (OverflowError, ValueError):
            return _FAILURE, index
        return value, index

    return (
        _parse_integer(
            text[integer_start:integer_end],
            text[start] == "-",
        ),
        index,
    )


def parse(text: str):
    if not isinstance(text, str):
        return None

    length = len(text)
    index = 0
    stack = []
    root = _MISSING
    expect_value = True

    def skip_whitespace(position):
        while (
            position < length
            and text[position] in _JSON_WHITESPACE
        ):
            position += 1
        return position

    def attach(value):
        nonlocal root
        if not stack:
            root = value
            return

        frame = stack[-1]
        if frame[0] == "array":
            frame[1].append(value)
            frame[2] = "array_next"
        else:
            frame[1][frame[3]] = value
            frame[2] = "object_next"

    def close_container(position):
        frame = stack.pop()
        attach(frame[1])
        return position + 1

    while True:
        index = skip_whitespace(index)

        if expect_value:
            if index >= length:
                return None

            char = text[index]
            parsed = _MISSING

            if char == "{":
                stack.append(["object", {}, "object_key_or_end", None])
                index += 1
                expect_value = False
                continue

            if char == "[":
                stack.append(["array", [], "array_first", None])
                index += 1
                expect_value = False
                continue

            if char == '"':
                value, new_index = _parse_string(text, index)
                if value is _FAILURE:
                    return None
            elif char == "-" or char in _DECIMAL_DIGITS:
                value, new_index = _parse_number(text, index)
                if value is _FAILURE:
                    return None
            elif text.startswith("true", index):
                value, new_index = True, index + 4
            elif text.startswith("false", index):
                value, new_index = False, index + 5
            elif text.startswith("null", index):
                value, new_index = None, index + 4
            else:
                return None

            index = new_index
            attach(value)
            expect_value = False
            continue

        if not stack:
            break

        frame = stack[-1]
        state = frame[2]

        if state == "array_first":
            if index < length and text[index] == "]":
                index = close_container(index)
            else:
                expect_value = True

        elif state == "array_value":
            expect_value = True

        elif state == "array_next":
            if index >= length:
                return None
            if text[index] == ",":
                index += 1
                frame[2] = "array_value"
                expect_value = True
            elif text[index] == "]":
                index = close_container(index)
            else:
                return None

        elif state == "object_key_or_end":
            if index < length and text[index] == "}":
                index = close_container(index)
                continue
            if index >= length or text[index] != '"':
                return None
            key, new_index = _parse_string(text, index)
            if key is _FAILURE:
                return None
            index = new_index
            frame[3] = key
            frame[2] = "object_colon"

        elif state == "object_key":
            if index >= length or text[index] != '"':
                return None
            key, new_index = _parse_string(text, index)
            if key is _FAILURE:
                return None
            index = new_index
            frame[3] = key
            frame[2] = "object_colon"

        elif state == "object_colon":
            if index >= length or text[index] != ":":
                return None
            index += 1
            frame[2] = "object_value"
            expect_value = True

        elif state == "object_value":
            expect_value = True

        elif state == "object_next":
            if index >= length:
                return None
            if text[index] == ",":
                index += 1
                frame[2] = "object_key"
            elif text[index] == "}":
                index = close_container(index)
            else:
                return None

        else:
            return None

    if root is _MISSING or index != length:
        return None

    return root
