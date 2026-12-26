import re

_NUM_RE = re.compile(r'-?(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?')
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


class _Invalid(Exception):
    pass


def _skip_ws(s, i):
    n = len(s)
    while i < n and s[i] in _WS:
        i += 1
    return i


def _hex4(s, i):
    h = s[i:i + 4]
    if len(h) != 4:
        raise _Invalid
    for ch in h:
        if ch not in _HEX:
            raise _Invalid
    return int(h, 16)


def _string(s, i):
    # s[i] is the opening quote
    n = len(s)
    i += 1
    parts = []
    while True:
        j = i
        while j < n:
            c = s[j]
            if c == '"' or c == '\\' or c < ' ':
                break
            j += 1
        if j >= n:
            raise _Invalid  # unterminated
        if j > i:
            parts.append(s[i:j])
        c = s[j]
        if c == '"':
            return ''.join(parts), j + 1
        if c != '\\':
            raise _Invalid  # raw control character
        j += 1
        if j >= n:
            raise _Invalid
        e = s[j]
        if e in _ESC:
            parts.append(_ESC[e])
            i = j + 1
        elif e == 'u':
            cp = _hex4(s, j + 1)
            i = j + 5
            if 0xD800 <= cp <= 0xDBFF and s[i:i + 2] == '\\u':
                lo = _hex4(s, i + 2)
                if 0xDC00 <= lo <= 0xDFFF:
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                    i += 6
            parts.append(chr(cp))
        else:
            raise _Invalid


def _to_int(tok):
    try:
        return int(tok)
    except ValueError:
        neg = tok.startswith('-')
        digits = tok[1:] if neg else tok
        v = 0
        for k in range(0, len(digits), 1000):
            chunk = digits[k:k + 1000]
            v = v * (10 ** len(chunk)) + int(chunk)
        return -v if neg else v


def _number(s, i):
    m = _NUM_RE.match(s, i)
    if m is None:
        raise _Invalid
    tok = m.group(0)
    if m.group(1) is None and m.group(2) is None:
        return _to_int(tok), m.end()
    return float(tok), m.end()


def _key(s, i):
    # parse `"key" :` starting at i (whitespace already skipped)
    n = len(s)
    if i >= n or s[i] != '"':
        raise _Invalid
    key, i = _string(s, i)
    i = _skip_ws(s, i)
    if i >= n or s[i] != ':':
        raise _Invalid
    return key, i + 1


def _parse(s):
    n = len(s)
    containers = []
    keys = []
    i = 0
    while True:
        # ---- parse a value starting at i ----
        i = _skip_ws(s, i)
        if i >= n:
            raise _Invalid
        c = s[i]
        if c == '{':
            i = _skip_ws(s, i + 1)
            if i < n and s[i] == '}':
                value = {}
                i += 1
            else:
                key, i = _key(s, i)
                containers.append({})
                keys.append(key)
                continue
        elif c == '[':
            i = _skip_ws(s, i + 1)
            if i < n and s[i] == ']':
                value = []
                i += 1
            else:
                containers.append([])
                keys.append(None)
                continue
        elif c == '"':
            value, i = _string(s, i)
        elif c == 't':
            if not s.startswith('true', i):
                raise _Invalid
            value = True
            i += 4
        elif c == 'f':
            if not s.startswith('false', i):
                raise _Invalid
            value = False
            i += 5
        elif c == 'n':
            if not s.startswith('null', i):
                raise _Invalid
            value = None
            i += 4
        elif c == '-' or '0' <= c <= '9':
            value, i = _number(s, i)
        else:
            raise _Invalid

        # ---- a value is complete; attach it to its parent ----
        while True:
            i = _skip_ws(s, i)
            if not containers:
                if i != n:
                    raise _Invalid  # trailing garbage
                return value
            if i >= n:
                raise _Invalid  # unterminated container
            top = containers[-1]
            c = s[i]
            if type(top) is list:
                top.append(value)
                if c == ',':
                    i += 1
                    break
                if c == ']':
                    i += 1
                    containers.pop()
                    keys.pop()
                    value = top
                    continue
                raise _Invalid
            else:
                top[keys[-1]] = value
                if c == ',':
                    i = _skip_ws(s, i + 1)
                    key, i = _key(s, i)
                    keys[-1] = key
                    break
                if c == '}':
                    i += 1
                    containers.pop()
                    keys.pop()
                    value = top
                    continue
                raise _Invalid


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        return _parse(text)
    except _Invalid:
        return None
    except (ValueError, OverflowError, MemoryError):
        return None
