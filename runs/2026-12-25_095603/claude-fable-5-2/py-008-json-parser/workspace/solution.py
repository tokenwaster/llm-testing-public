import re

_NUMBER_RE = re.compile(r'-?(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?')
_WS = ' \t\n\r'
_HEX = frozenset('0123456789abcdefABCDEF')
_ESC = {
    '"': '"',
    '\\': '\\',
    '/': '/',
    'b': '\b',
    'f': '\f',
    'n': '\n',
    'r': '\r',
    't': '\t',
}


class _ParseError(Exception):
    pass


def _skip_ws(s, i, n):
    while i < n and s[i] in _WS:
        i += 1
    return i


def _hex4(s, i, n):
    if i + 4 > n:
        raise _ParseError()
    h = s[i:i + 4]
    for ch in h:
        if ch not in _HEX:
            raise _ParseError()
    return int(h, 16)


def _parse_string(s, i, n):
    # s[i] must be the opening quote
    if i >= n or s[i] != '"':
        raise _ParseError()
    i += 1
    parts = []
    start = i
    while True:
        if i >= n:
            raise _ParseError()
        c = s[i]
        if c == '"':
            parts.append(s[start:i])
            return ''.join(parts), i + 1
        if c == '\\':
            parts.append(s[start:i])
            i += 1
            if i >= n:
                raise _ParseError()
            e = s[i]
            if e in _ESC:
                parts.append(_ESC[e])
                i += 1
            elif e == 'u':
                cp = _hex4(s, i + 1, n)
                i += 5
                if 0xD800 <= cp <= 0xDBFF and s[i:i + 2] == '\\u':
                    low = _hex4(s, i + 2, n)
                    if 0xDC00 <= low <= 0xDFFF:
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)
                        i += 6
                parts.append(chr(cp))
            else:
                raise _ParseError()
            start = i
        elif c < ' ':
            raise _ParseError()
        else:
            i += 1


def _parse_key_and_colon(s, i, n):
    key, i = _parse_string(s, i, n)
    i = _skip_ws(s, i, n)
    if i >= n or s[i] != ':':
        raise _ParseError()
    i = _skip_ws(s, i + 1, n)
    return key, i


def _parse(s):
    n = len(s)
    i = _skip_ws(s, 0, n)
    stack = []  # entries: [container, pending_key]

    while True:
        # Expect a value at position i
        if i >= n:
            raise _ParseError()
        c = s[i]
        if c == '{':
            d = {}
            i = _skip_ws(s, i + 1, n)
            if i < n and s[i] == '}':
                value = d
                i += 1
            else:
                key, i = _parse_key_and_colon(s, i, n)
                stack.append([d, key])
                continue
        elif c == '[':
            a = []
            i = _skip_ws(s, i + 1, n)
            if i < n and s[i] == ']':
                value = a
                i += 1
            else:
                stack.append([a, None])
                continue
        elif c == '"':
            value, i = _parse_string(s, i, n)
        elif c == 't':
            if s.startswith('true', i):
                value = True
                i += 4
            else:
                raise _ParseError()
        elif c == 'f':
            if s.startswith('false', i):
                value = False
                i += 5
            else:
                raise _ParseError()
        elif c == 'n':
            if s.startswith('null', i):
                value = None
                i += 4
            else:
                raise _ParseError()
        elif c == '-' or '0' <= c <= '9':
            m = _NUMBER_RE.match(s, i)
            if m is None:
                raise _ParseError()
            tok = m.group(0)
            if m.group(1) is None and m.group(2) is None:
                value = int(tok)
            else:
                value = float(tok)
            i = m.end()
        else:
            raise _ParseError()

        # A value has been completed; attach it to enclosing containers
        while True:
            i = _skip_ws(s, i, n)
            if not stack:
                if i != n:
                    raise _ParseError()
                return value
            if i >= n:
                raise _ParseError()
            top = stack[-1]
            container = top[0]
            c = s[i]
            if type(container) is list:
                container.append(value)
                if c == ',':
                    i = _skip_ws(s, i + 1, n)
                    break
                elif c == ']':
                    i += 1
                    stack.pop()
                    value = container
                else:
                    raise _ParseError()
            else:
                container[top[1]] = value
                if c == ',':
                    i = _skip_ws(s, i + 1, n)
                    key, i = _parse_key_and_colon(s, i, n)
                    top[1] = key
                    break
                elif c == '}':
                    i += 1
                    stack.pop()
                    value = container
                else:
                    raise _ParseError()


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        return _parse(text)
    except Exception:
        return None
