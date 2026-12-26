import re

_WS = re.compile(r'[ \t\n\r]*')
_NUMBER = re.compile(r'(-?(?:0|[1-9][0-9]*))(\.[0-9]+)?([eE][+-]?[0-9]+)?')
_CHUNK = re.compile(r'[^"\\\x00-\x1f]*')
_HEX4 = re.compile(r'[0-9a-fA-F]{4}')

_ESCAPES = {
    '"': '"', '\\': '\\', '/': '/', 'b': '\b',
    'f': '\f', 'n': '\n', 'r': '\r', 't': '\t',
}
_LITERALS = (('true', True), ('false', False), ('null', None))


class _ParseError(Exception):
    pass


def _skip_ws(text, pos):
    return _WS.match(text, pos).end()


def _parse_hex4(text, pos):
    m = _HEX4.match(text, pos)
    if m is None:
        raise _ParseError
    return int(m.group(), 16)


def _parse_string(text, pos):
    """Parse a string whose opening quote is at text[pos]."""
    if text[pos:pos + 1] != '"':
        raise _ParseError
    pos += 1
    parts = []
    while True:
        m = _CHUNK.match(text, pos)
        parts.append(m.group())
        pos = m.end()
        ch = text[pos:pos + 1]
        if ch == '"':
            return ''.join(parts), pos + 1
        if ch != '\\':
            raise _ParseError  # end of input or raw control character
        esc = text[pos + 1:pos + 2]
        if esc == 'u':
            code = _parse_hex4(text, pos + 2)
            pos += 6
            if 0xD800 <= code <= 0xDBFF and text[pos:pos + 2] == '\\u':
                low = _parse_hex4(text, pos + 2)
                if 0xDC00 <= low <= 0xDFFF:
                    code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                    pos += 6
            parts.append(chr(code))
        elif esc in _ESCAPES:
            parts.append(_ESCAPES[esc])
            pos += 2
        else:
            raise _ParseError


def _to_int(digits):
    try:
        return int(digits)
    except ValueError:
        # Python limits the length of int() string conversions; go piecewise.
        negative = digits.startswith('-')
        if negative:
            digits = digits[1:]
        result = 0
        for i in range(0, len(digits), 600):
            piece = digits[i:i + 600]
            result = result * 10 ** len(piece) + int(piece)
        return -result if negative else result


def _parse_scalar(text, pos):
    if text[pos:pos + 1] == '"':
        return _parse_string(text, pos)
    for word, value in _LITERALS:
        if text.startswith(word, pos):
            return value, pos + len(word)
    m = _NUMBER.match(text, pos)
    if m is None:
        raise _ParseError
    if m.group(2) is None and m.group(3) is None:
        return _to_int(m.group(1)), m.end()
    return float(m.group()), m.end()


def _parse_key(text, pos):
    """Parse whitespace, a key and its colon."""
    key, pos = _parse_string(text, _skip_ws(text, pos))
    pos = _skip_ws(text, pos)
    if text[pos:pos + 1] != ':':
        raise _ParseError
    return key, pos + 1


def _parse_document(text):
    # An explicit stack is used so deep nesting cannot exhaust recursion.
    stack = []  # entries are [container, pending_key]
    pos = 0
    while True:
        pos = _skip_ws(text, pos)
        ch = text[pos:pos + 1]
        if ch == '{':
            pos = _skip_ws(text, pos + 1)
            if text[pos:pos + 1] != '}':
                key, pos = _parse_key(text, pos)
                stack.append([{}, key])
                continue
            value = {}
            pos += 1
        elif ch == '[':
            pos = _skip_ws(text, pos + 1)
            if text[pos:pos + 1] != ']':
                stack.append([[], None])
                continue
            value = []
            pos += 1
        else:
            value, pos = _parse_scalar(text, pos)

        # Attach the finished value, closing as many containers as possible.
        while True:
            pos = _skip_ws(text, pos)
            if not stack:
                if pos != len(text):
                    raise _ParseError
                return value
            top = stack[-1]
            container = top[0]
            is_object = isinstance(container, dict)
            if is_object:
                container[top[1]] = value
            else:
                container.append(value)
            ch = text[pos:pos + 1]
            pos += 1
            if ch == ',':
                if is_object:
                    top[1], pos = _parse_key(text, pos)
                break
            if ch != ('}' if is_object else ']'):
                raise _ParseError
            stack.pop()
            value = container


def parse(text: str):
    """Parse a JSON document; return None if it is not valid JSON."""
    if not isinstance(text, str):
        return None
    try:
        return _parse_document(text)
    except _ParseError:
        return None
