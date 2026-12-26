import re

_WS = re.compile(r'[ \t\n\r]*')
_NUMBER = re.compile(r'-?(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?')
_PLAIN = re.compile(r'[^"\\\x00-\x1f]*')
_HEX4 = re.compile(r'[0-9a-fA-F]{4}')
_ESCAPES = {
    '"': '"', '\\': '\\', '/': '/', 'b': '\b',
    'f': '\f', 'n': '\n', 'r': '\r', 't': '\t',
}


class _Invalid(Exception):
    pass


def _skip(text, i):
    return _WS.match(text, i).end()


def _to_int(s):
    # Convert in chunks to avoid Python's limit on very long int strings.
    if len(s) <= 600:
        return int(s)
    negative = s.startswith('-')
    digits = s[1:] if negative else s
    value = 0
    for start in range(0, len(digits), 600):
        chunk = digits[start:start + 600]
        value = value * 10 ** len(chunk) + int(chunk)
    return -value if negative else value


def _string(text, i):
    # text[i] is the opening quote
    i += 1
    parts = []
    while True:
        end = _PLAIN.match(text, i).end()
        parts.append(text[i:end])
        i = end
        if i >= len(text):
            raise _Invalid
        c = text[i]
        if c == '"':
            return ''.join(parts), i + 1
        if c != '\\':
            raise _Invalid
        e = text[i + 1:i + 2]
        if e in _ESCAPES:
            parts.append(_ESCAPES[e])
            i += 2
        elif e == 'u' and _HEX4.match(text, i + 2):
            code = int(text[i + 2:i + 6], 16)
            i += 6
            if (0xD800 <= code <= 0xDBFF and text.startswith('\\u', i)
                    and _HEX4.match(text, i + 2)):
                low = int(text[i + 2:i + 6], 16)
                if 0xDC00 <= low <= 0xDFFF:
                    code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                    i += 6
            parts.append(chr(code))
        else:
            raise _Invalid


def _key(text, i):
    if not text.startswith('"', i):
        raise _Invalid
    key, i = _string(text, i)
    i = _skip(text, i)
    if not text.startswith(':', i):
        raise _Invalid
    return key, _skip(text, i + 1)


def _document(text):
    stack = []  # entries: [container, pending_key]
    i = _skip(text, 0)
    while True:
        c = text[i:i + 1]
        if c == '{':
            i = _skip(text, i + 1)
            if text.startswith('}', i):
                value = {}
                i += 1
            else:
                key, i = _key(text, i)
                stack.append([{}, key])
                continue
        elif c == '[':
            i = _skip(text, i + 1)
            if text.startswith(']', i):
                value = []
                i += 1
            else:
                stack.append([[], None])
                continue
        elif c == '"':
            value, i = _string(text, i)
        elif text.startswith('true', i):
            value, i = True, i + 4
        elif text.startswith('false', i):
            value, i = False, i + 5
        elif text.startswith('null', i):
            value, i = None, i + 4
        else:
            m = _NUMBER.match(text, i)
            if not m:
                raise _Invalid
            if m.group(1) or m.group(2):
                value = float(m.group())
            else:
                value = _to_int(m.group())
            i = m.end()

        # Attach the completed value, closing any finished containers.
        while True:
            i = _skip(text, i)
            if not stack:
                if i != len(text):
                    raise _Invalid
                return value
            frame = stack[-1]
            container = frame[0]
            is_list = isinstance(container, list)
            if is_list:
                container.append(value)
            else:
                container[frame[1]] = value
            sep = text[i:i + 1]
            if sep == ',':
                i = _skip(text, i + 1)
                if not is_list:
                    frame[1], i = _key(text, i)
                break
            if sep != (']' if is_list else '}'):
                raise _Invalid
            i += 1
            value = stack.pop()[0]


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        return _document(text)
    except _Invalid:
        return None
