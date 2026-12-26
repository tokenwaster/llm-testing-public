import re

_WS = re.compile(r'[ \t\n\r]*')
_NUM = re.compile(r'-?(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?')
_PLAIN = re.compile(r'[^"\\\x00-\x1f]*')
_HEX = re.compile(r'[0-9a-fA-F]{4}')
_ESC = {'"': '"', '\\': '\\', '/': '/', 'b': '\b', 'f': '\f',
        'n': '\n', 'r': '\r', 't': '\t'}


def _skip(s, i):
    return _WS.match(s, i).end()


def _string(s, i):
    if s[i:i + 1] != '"':
        raise ValueError
    i += 1
    parts = []
    while True:
        m = _PLAIN.match(s, i)
        parts.append(m.group())
        i = m.end()
        c = s[i:i + 1]
        if c == '"':
            return ''.join(parts), i + 1
        if c != '\\':
            raise ValueError
        e = s[i + 1:i + 2]
        i += 2
        if e in _ESC:
            parts.append(_ESC[e])
        elif e == 'u' and _HEX.match(s, i):
            code = int(s[i:i + 4], 16)
            i += 4
            if (0xD800 <= code <= 0xDBFF and s.startswith('\\u', i)
                    and _HEX.match(s, i + 2)):
                low = int(s[i + 2:i + 6], 16)
                if 0xDC00 <= low <= 0xDFFF:
                    code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                    i += 6
            parts.append(chr(code))
        else:
            raise ValueError


def _int(text):
    # Chunked conversion avoids Python's int-from-string digit limit.
    digits = text.lstrip('-')
    value = 0
    for i in range(0, len(digits), 600):
        chunk = digits[i:i + 600]
        value = value * 10 ** len(chunk) + int(chunk)
    return -value if text.startswith('-') else value


def _scalar(s, i):
    if s[i:i + 1] == '"':
        return _string(s, i)
    for word, value in (('true', True), ('false', False), ('null', None)):
        if s.startswith(word, i):
            return value, i + len(word)
    m = _NUM.match(s, i)
    if not m:
        raise ValueError
    token = m.group()
    if m.group(1) or m.group(2):
        return float(token), m.end()
    return _int(token), m.end()


def _key(s, i):
    key, i = _string(s, i)
    i = _skip(s, i)
    if s[i:i + 1] != ':':
        raise ValueError
    return key, _skip(s, i + 1)


def _document(s):
    stack = []  # (container, pending key)
    i = _skip(s, 0)
    while True:
        c = s[i:i + 1]
        if c == '[' or c == '{':
            container = [] if c == '[' else {}
            i = _skip(s, i + 1)
            if s[i:i + 1] == (']' if c == '[' else '}'):
                value = container
                i += 1
            else:
                key = None
                if c == '{':
                    key, i = _key(s, i)
                stack.append((container, key))
                continue
        else:
            value, i = _scalar(s, i)

        # Attach the value, closing any containers that end here.
        while True:
            i = _skip(s, i)
            if not stack:
                if i != len(s):
                    raise ValueError
                return value
            container, key = stack[-1]
            is_list = isinstance(container, list)
            if is_list:
                container.append(value)
            else:
                container[key] = value
            c = s[i:i + 1]
            if c == ',':
                i = _skip(s, i + 1)
                if not is_list:
                    key, i = _key(s, i)
                    stack[-1] = (container, key)
                break
            if c != (']' if is_list else '}'):
                raise ValueError
            stack.pop()
            value = container
            i += 1


def parse(text: str):
    try:
        return _document(text)
    except ValueError:
        return None
