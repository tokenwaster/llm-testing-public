def parse(text: str):
    _FAIL = object()
    pos = 0

    def skip_whitespace():
        nonlocal pos
        while pos < len(text) and text[pos] in ' \t\n\r':
            pos += 1

    def parse_value():
        skip_whitespace()
        if pos >= len(text):
            return _FAIL
        ch = text[pos]
        if ch == '{':
            return parse_object()
        elif ch == '[':
            return parse_array()
        elif ch == '"':
            return parse_string()
        elif ch == 't':
            return parse_true()
        elif ch == 'f':
            return parse_false()
        elif ch == 'n':
            return parse_null()
        elif ch == '-' or ch.isdigit():
            return parse_number()
        else:
            return _FAIL

    def parse_object():
        nonlocal pos
        pos += 1  # skip '{'
        skip_whitespace()
        result = {}
        if pos < len(text) and text[pos] == '}':
            pos += 1
            return result
        while True:
            skip_whitespace()
            key = parse_string()
            if key is _FAIL:
                return _FAIL
            skip_whitespace()
            if pos >= len(text) or text[pos] != ':':
                return _FAIL
            pos += 1  # skip ':'
            value = parse_value()
            if value is _FAIL:
                return _FAIL
            result[key] = value
            skip_whitespace()
            if pos >= len(text):
                return _FAIL
            if text[pos] == '}':
                pos += 1
                return result
            elif text[pos] != ',':
                return _FAIL
            pos += 1  # skip ','
            # Check for trailing comma
            skip_whitespace()
            if pos < len(text) and text[pos] == '}':
                return _FAIL

    def parse_array():
        nonlocal pos
        pos += 1  # skip '['
        skip_whitespace()
        result = []
        if pos < len(text) and text[pos] == ']':
            pos += 1
            return result
        while True:
            value = parse_value()
            if value is _FAIL:
                return _FAIL
            result.append(value)
            skip_whitespace()
            if pos >= len(text):
                return _FAIL
            if text[pos] == ']':
                pos += 1
                return result
            elif text[pos] != ',':
                return _FAIL
            pos += 1  # skip ','
            # Check for trailing comma
            skip_whitespace()
            if pos < len(text) and text[pos] == ']':
                return _FAIL

    def parse_string():
        nonlocal pos
        if pos >= len(text) or text[pos] != '"':
            return _FAIL
        pos += 1  # skip opening quote
        result = []
        while pos < len(text) and text[pos] != '"':
            ch = text[pos]
            if ch == '\\':
                pos += 1
                if pos >= len(text):
                    return _FAIL
                esc = text[pos]
                if esc == '"':
                    result.append('"')
                elif esc == '\\':
                    result.append('\\')
                elif esc == '/':
                    result.append('/')
                elif esc == 'b':
                    result.append('\b')
                elif esc == 'f':
                    result.append('\f')
                elif esc == 'n':
                    result.append('\n')
                elif esc == 'r':
                    result.append('\r')
                elif esc == 't':
                    result.append('\t')
                elif esc == 'u':
                    pos += 1
                    if pos + 4 > len(text):
                        return _FAIL
                    hex_str = text[pos:pos+4]
                    try:
                        code = int(hex_str, 16)
                    except ValueError:
                        return _FAIL
                    result.append(chr(code))
                    pos += 4
                    continue
                else:
                    return _FAIL  # invalid escape
            else:
                result.append(ch)
            pos += 1

        if pos >= len(text) or text[pos] != '"':
            return _FAIL  # unterminated string
        pos += 1  # skip closing quote
        return ''.join(result)

    def parse_true():
        nonlocal pos
        if text[pos:pos+4] == 'true':
            pos += 4
            return True
        return _FAIL

    def parse_false():
        nonlocal pos
        if text[pos:pos+5] == 'false':
            pos += 5
            return False
        return _FAIL

    def parse_null():
        nonlocal pos
        if text[pos:pos+4] == 'null':
            pos += 4
            return None
        return _FAIL

    def parse_number():
        nonlocal pos
        start = pos

        # Handle optional minus
        if pos < len(text) and text[pos] == '-':
            pos += 1

        # Parse integer part
        if pos >= len(text):
            return _FAIL

        if text[pos] == '0':
            pos += 1
            # Check for leading zero followed by digit
            if pos < len(text) and text[pos].isdigit():
                return _FAIL  # leading zero like 007
        elif text[pos].isdigit():
            pos += 1
            while pos < len(text) and text[pos].isdigit():
                pos += 1
        else:
            return _FAIL  # invalid start of number

        # Check for fraction
        is_float = False
        if pos < len(text) and text[pos] == '.':
            is_float = True
            pos += 1
            if pos >= len(text) or not text[pos].isdigit():
                return _FAIL  # need at least one digit after decimal point
            while pos < len(text) and text[pos].isdigit():
                pos += 1

        # Check for exponent
        if pos < len(text) and text[pos] in ('e', 'E'):
            is_float = True
            pos += 1
            if pos < len(text) and text[pos] in ('+', '-'):
                pos += 1
            if pos >= len(text) or not text[pos].isdigit():
                return _FAIL  # need at least one digit in exponent
            while pos < len(text) and text[pos].isdigit():
                pos += 1

        num_str = text[start:pos]
        if is_float:
            return float(num_str)
        else:
            return int(num_str)

    result = parse_value()
    if result is _FAIL:
        return None

    # Check for trailing garbage
    skip_whitespace()
    if pos < len(text):
        return None

    return result
