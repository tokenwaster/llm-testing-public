def parse(text: str):
    pos = [0]

    def skip_whitespace():
        while pos[0] < len(text) and text[pos[0]] in ' \t\n\r':
            pos[0] += 1

    def parse_value():
        skip_whitespace()
        if pos[0] >= len(text):
            return None

        c = text[pos[0]]

        if c == '{':
            return parse_object()
        elif c == '[':
            return parse_array()
        elif c == '"':
            return parse_string()
        elif c == 't':
            if text[pos[0]:pos[0] + 4] == 'true':
                pos[0] += 4
                return True
            return None
        elif c == 'f':
            if text[pos[0]:pos[0] + 5] == 'false':
                pos[0] += 5
                return False
            return None
        elif c == 'n':
            if text[pos[0]:pos[0] + 4] == 'null':
                pos[0] += 4
                return None
            return None
        else:
            return parse_number()

    def parse_object():
        pos[0] += 1  # skip '{'
        skip_whitespace()
        result = {}

        if pos[0] < len(text) and text[pos[0]] == '}':
            pos[0] += 1
            return result

        while True:
            skip_whitespace()
            key = parse_string()
            if key is None:
                return None
            skip_whitespace()
            if pos[0] >= len(text) or text[pos[0]] != ':':
                return None
            pos[0] += 1  # skip ':'
            skip_whitespace()
            value = parse_value()
            if value is None:
                return None
            result[key] = value

            skip_whitespace()
            if pos[0] >= len(text):
                return None
            c = text[pos[0]]
            if c == '}':
                pos[0] += 1
                return result
            elif c == ',':
                pos[0] += 1
                continue
            else:
                return None

    def parse_array():
        pos[0] += 1  # skip '['
        skip_whitespace()
        result = []

        if pos[0] < len(text) and text[pos[0]] == ']':
            pos[0] += 1
            return result

        while True:
            skip_whitespace()
            value = parse_value()
            if value is None:
                return None
            result.append(value)

            skip_whitespace()
            if pos[0] >= len(text):
                return None
            c = text[pos[0]]
            if c == ']':
                pos[0] += 1
                return result
            elif c == ',':
                pos[0] += 1
                continue
            else:
                return None

    def parse_string():
        pos[0] += 1  # skip opening '"'
        result = []
        while pos[0] < len(text):
            c = text[pos[0]]
            if c == '"':
                pos[0] += 1
                return ''.join(result)
            elif c == '\\':
                pos[0] += 1
                if pos[0] >= len(text):
                    return None
                esc = text[pos[0]]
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
                    pos[0] += 1
                    if pos[0] + 4 > len(text):
                        return None
                    hex_str = text[pos[0]:pos[0] + 4]
                    try:
                        code = int(hex_str, 16)
                    except ValueError:
                        return None
                    pos[0] += 4
                    result.append(chr(code))
                else:
                    return None
            else:
                result.append(c)
                pos[0] += 1

        return None  # unterminated string

    def parse_number():
        start = pos[0]
        if pos[0] >= len(text):
            return None

        is_float = False

        # Optional minus sign
        if text[pos[0]] == '-':
            pos[0] += 1

        # Must have at least one digit
        if pos[0] >= len(text) or not text[pos[0]].isdigit():
            return None

        # Integer part
        while pos[0] < len(text) and text[pos[0]].isdigit():
            pos[0] += 1

        # Fractional part
        if pos[0] < len(text) and text[pos[0]] == '.':
            is_float = True
            pos[0] += 1
            if pos[0] >= len(text) or not text[pos[0]].isdigit():
                return None
            while pos[0] < len(text) and text[pos[0]].isdigit():
                pos[0] += 1

        # Exponent part
        if pos[0] < len(text) and text[pos[0]] in 'eE':
            is_float = True
            pos[0] += 1
            if pos[0] < len(text) and text[pos[0]] in '+-':
                pos[0] += 1
            if pos[0] >= len(text) or not text[pos[0]].isdigit():
                return None
            while pos[0] < len(text) and text[pos[0]].isdigit():
                pos[0] += 1

        num_str = text[start:pos[0]]

        # Check for leading zeros in the integer part
        int_end = start
        while int_end < pos[0] and text[int_end].isdigit():
            int_end += 1
        int_part = text[start:int_end]
        if len(int_part) > 1 and int_part[0] == '0':
            return None

        if is_float:
            return float(num_str)
        else:
            return int(num_str)

    # Parse root value
    skip_whitespace()
    if pos[0] >= len(text):
        return None

    result = parse_value()
    if result is None:
        return None

    # Check for trailing garbage
    skip_whitespace()
    if pos[0] < len(text):
        return None

    return result
