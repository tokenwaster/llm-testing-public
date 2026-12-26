import re


_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_HEX = re.compile(r"[0-9a-fA-F]{4}")
_ESCAPES = {
    '"': '"',
    '\\': '\\',
    '/': '/',
    'b': '\b',
    'f': '\f',
    'n': '\n',
    'r': '\r',
    't': '\t',
}


def parse(text: str):
    if not isinstance(text, str):
        return None

    i = 0
    n = len(text)

    def skip_whitespace():
        nonlocal i
        while i < n and text[i] in ' \t\r\n':
            i += 1

    def parse_string():
        nonlocal i
        if i >= n or text[i] != '"':
            raise ValueError

        i += 1
        chars = []

        while i < n:
            ch = text[i]
            i += 1

            if ch == '"':
                return ''.join(chars)

            if ord(ch) < 32:
                raise ValueError

            if ch != '\\':
                chars.append(ch)
                continue

            if i >= n:
                raise ValueError

            esc = text[i]
            i += 1

            if esc in _ESCAPES:
                chars.append(_ESCAPES[esc])
            elif esc == 'u':
                match = _HEX.match(text, i)
                if match is None:
                    raise ValueError

                code = int(match.group(), 16)
                i += 4

                if 0xD800 <= code <= 0xDBFF and text.startswith('\\u', i):
                    low_match = _HEX.match(text, i + 2)
                    if low_match is not None:
                        low = int(low_match.group(), 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                            i += 6

                chars.append(chr(code))
            else:
                raise ValueError

        raise ValueError

    def parse_number():
        nonlocal i
        match = _NUMBER.match(text, i)
        if match is None:
            raise ValueError

        token = match.group()
        i = match.end()

        if '.' in token or 'e' in token or 'E' in token:
            return float(token)

        try:
            return int(token)
        except ValueError:
            # Handle integers exceeding Python's decimal conversion limit.
            negative = token.startswith('-')
            digits = token[1:] if negative else token
            value = 0
            for start in range(0, len(digits), 9):
                chunk = digits[start:start + 9]
                value = value * (10 ** len(chunk)) + int(chunk)
            return -value if negative else value

    try:
        stack = []
        skip_whitespace()

        while True:
            if i >= n:
                return None

            ch = text[i]

            if ch == '{':
                i += 1
                skip_whitespace()
                value = {}

                if i < n and text[i] == '}':
                    i += 1
                else:
                    key = parse_string()
                    skip_whitespace()
                    if i >= n or text[i] != ':':
                        return None
                    i += 1
                    skip_whitespace()
                    stack.append((value, key))
                    continue

            elif ch == '[':
                i += 1
                skip_whitespace()
                value = []

                if i < n and text[i] == ']':
                    i += 1
                else:
                    stack.append((value, None))
                    continue

            elif ch == '"':
                value = parse_string()

            elif ch == '-' or '0' <= ch <= '9':
                value = parse_number()

            elif text.startswith('true', i):
                value = True
                i += 4

            elif text.startswith('false', i):
                value = False
                i += 5

            elif text.startswith('null', i):
                value = None
                i += 4

            else:
                return None

            while True:
                skip_whitespace()

                if not stack:
                    return value if i == n else None

                container, key = stack[-1]

                if isinstance(container, list):
                    container.append(value)
                    closing = ']'
                else:
                    container[key] = value
                    closing = '}'

                if i >= n:
                    return None

                if text[i] == closing:
                    i += 1
                    stack.pop()
                    value = container
                    continue

                if text[i] != ',':
                    return None

                i += 1
                skip_whitespace()

                if isinstance(container, dict):
                    key = parse_string()
                    skip_whitespace()
                    if i >= n or text[i] != ':':
                        return None
                    i += 1
                    skip_whitespace()
                    stack[-1] = (container, key)

                break

    except (ValueError, OverflowError):
        return None
