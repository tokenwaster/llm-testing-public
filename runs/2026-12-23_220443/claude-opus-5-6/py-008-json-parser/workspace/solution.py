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


class _Invalid(Exception):
    pass


def _skip(text, i):
    return _WS.match(text, i).end()


def _hex4(text, i):
    m = _HEX4.match(text, i)
    if m is None:
        raise _Invalid
    return int(m.group(), 16)


def _string(text, i):
    """Parse a string whose opening quote is at index i."""
    if text[i:i + 1] != '"':
        raise _Invalid
    i += 1
    parts = []
    while True:
        m = _CHUNK.match(text, i)
        parts.append(m.group())
        i = m.end()
        c = text[i:i + 1]
        if c == '"':
            return ''.join(parts), i + 1
        if c != '\\':
            raise _Invalid  # end of input or raw control character
        e = text[i + 1:i + 2]
        if e == 'u':
            code = _hex4(text, i + 2)
            i += 6
            if 0xD800 <= code <= 0xDBFF and text[i:i + 2] == '\\u':
                low = _hex4(text, i + 2)
                if 0xDC00 <= low <= 0xDFFF:
                    code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                    i += 6
            parts.append(chr(code))
        elif e in _ESCAPES:
            parts.append(_ESCAPES[e])
            i += 2
        else:
            raise _Invalid


def _to_int(s):
    try:
        return int(s)
    except ValueError:
        # Python limits the length of int() input; convert in pieces.
        negative = s[0] == '-'
        digits = s[1:] if negative else s
        n = 0
        for k in range(0, len(digits), 500):
            piece = digits[k:k + 500]
            n = n * 10 ** len(piece) + int(piece)
        return -n if negative else n


def _scalar(text, i):
    if text[i:i + 1] == '"':
        return _string(text, i)
    for word, value in _LITERALS:
        if text.startswith(word, i):
            return value, i + len(word)
    m = _NUMBER.match(text, i)
    if m is None:
        raise _Invalid
    if m.group(2) is None and m.group(3) is None:
        return _to_int(m.group(1)), m.end()
    return float(m.group()), m.end()


def _key(text, i):
    """Parse a key and its colon, returning the key and the next index."""
    key, i = _string(text, _skip(text, i))
    i = _skip(text, i)
    if text[i:i + 1] != ':':
        raise _Invalid
    return key, i + 1


def _document(text):
    # Uses an explicit stack so deep nesting cannot hit the recursion limit.
    stack = []  # (container, pending key) pairs
    i = 0
    while True:
        # A value is expected here.
        i = _skip(text, i)
        c = text[i:i + 1]
        if c == '{':
            i = _skip(text, i + 1)
            value = {}
            if text[i:i + 1] != '}':
                key, i = _key(text, i)
                stack.append((value, key))
                continue
            i += 1
        elif c == '[':
            i = _skip(text, i + 1)
            value = []
            if text[i:i + 1] != ']':
                stack.append((value, None))
                continue
            i += 1
        else:
            value, i = _scalar(text, i)

        # A value is complete: attach it and close finished containers.
        while True:
            i = _skip(text, i)
            if not stack:
                if i != len(text):
                    raise _Invalid
                return value
            container, key = stack.pop()
            is_dict = isinstance(container, dict)
            if is_dict:
                container[key] = value
            else:
                container.append(value)
            c = text[i:i + 1]
            i += 1
            if c == ',':
                if is_dict:
                    key, i = _key(text, i)
                stack.append((container, key))
                break
            if c != ('}' if is_dict else ']'):
                raise _Invalid
            value = container


def parse(text: str):
    """Parse a JSON document; return None if it is not valid JSON."""
    if not isinstance(text, str):
        return None
    try:
        return _document(text)
    except _Invalid:
        return None
