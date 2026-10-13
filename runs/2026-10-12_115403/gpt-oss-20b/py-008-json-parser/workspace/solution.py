# solution.py

import sys
from typing import Any

def parse(text: str) -> Any:
    """
    Parse a JSON document and return the corresponding Python object.
    Returns None for invalid input.
    """

    class ParserError(Exception):
        pass

    # Position in text
    i = 0
    n = len(text)

    def skip_whitespace() -> None:
        nonlocal i
        while i < n and text[i] in ' \t\n\r':
            i += 1

    def parse_value() -> Any:
        nonlocal i
        skip_whitespace()
        if i >= n:
            raise ParserError("Unexpected end of input")

        ch = text[i]
        if ch == '{':
            return parse_object()
        elif ch == '[':
            return parse_array()
        elif ch == '"':
            return parse_string()
        elif ch == 't' and text.startswith('true', i):
            i += 4
            return True
        elif ch == 'f' and text.startswith('false', i):
            i += 5
            return False
        elif ch == 'n' and text.startswith('null', i):
            i += 4
            return None
        else:
            # number
            return parse_number()

    def parse_object() -> dict:
        nonlocal i
        obj = {}
        if text[i] != '{':
            raise ParserError("Expected '{'")
        i += 1
        skip_whitespace()
        if i < n and text[i] == '}':  # empty object
            i += 1
            return obj

        while True:
            skip_whitespace()
            if i >= n or text[i] != '"':
                raise ParserError("Expected string key")
            key = parse_string()
            skip_whitespace()
            if i >= n or text[i] != ':':
                raise ParserError("Expected ':' after key")
            i += 1
            value = parse_value()
            obj[key] = value
            skip_whitespace()
            if i >= n:
                raise ParserError("Unexpected end in object")
            if text[i] == '}':
                i += 1
                break
            elif text[i] == ',':
                i += 1
                continue
            else:
                raise ParserError("Expected ',' or '}' in object")
        return obj

    def parse_array() -> list:
        nonlocal i
        arr = []
        if text[i] != '[':
            raise ParserError("Expected '['")
        i += 1
        skip_whitespace()
        if i < n and text[i] == ']':  # empty array
            i += 1
            return arr

        while True:
            val = parse_value()
            arr.append(val)
            skip_whitespace()
            if i >= n:
                raise ParserError("Unexpected end in array")
            if text[i] == ']':
                i += 1
                break
            elif text[i] == ',':
                i += 1
                continue
            else:
                raise ParserError("Expected ',' or ']' in array")
        return arr

    def parse_string() -> str:
        nonlocal i
        if text[i] != '"':
            raise ParserError("Expected '\"'")
        i += 1
        result = []
        while True:
            if i >= n:
                raise ParserError("Unterminated string")
            ch = text[i]
            if ch == '"':
                i += 1
                break
            if ch == '\\':
                i += 1
                if i >= n:
                    raise ParserError("Unterminated escape")
                esc = text[i]
                if esc == '"' or esc == '\\' or esc == '/':
                    result.append(esc)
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
                    # unicode escape: \uXXXX
                    if i + 4 >= n:
                        raise ParserError("Incomplete Unicode escape")
                    hex_digits = text[i+1:i+5]
                    try:
                        codepoint = int(hex_digits, 16)
                    except ValueError:
                        raise ParserError("Invalid Unicode escape")
                    result.append(chr(codepoint))
                    i += 4
                else:
                    raise ParserError(f"Invalid escape \\{esc}")
            else:
                # any other character is allowed in JSON string
                result.append(ch)
            i += 1
        return ''.join(result)

    def parse_number() -> Any:
        nonlocal i
        start = i
        if text[i] == '-':
            i += 1
            if i >= n or not text[i].isdigit():
                raise ParserError("Invalid number")
        # integer part: cannot have leading zeros unless single zero
        if text[i] == '0':
            i += 1
        else:
            if not text[i].isdigit():
                raise ParserError("Invalid number")
            while i < n and text[i].isdigit():
                i += 1

        is_float = False
        # fractional part
        if i < n and text[i] == '.':
            is_float = True
            i += 1
            if i >= n or not text[i].isdigit():
                raise ParserError("Invalid number fraction")
            while i < n and text[i].isdigit():
                i += 1

        # exponent part
        if i < n and (text[i] == 'e' or text[i] == 'E'):
            is_float = True
            i += 1
            if i < n and (text[i] == '+' or text[i] == '-'):
                i += 1
            if i >= n or not text[i].isdigit():
                raise ParserError("Invalid number exponent")
            while i < n and text[i].isdigit():
                i += 1

        num_str = text[start:i]
        try:
            if is_float:
                return float(num_str)
            else:
                return int(num_str)
        except ValueError:
            raise ParserError("Number parsing error")

    # Main parse
    try:
        value = parse_value()
        skip_whitespace()
        if i != n:
            # trailing garbage
            return None
        return value
    except ParserError:
        return None


# If run as script, provide simple test harness (not required by tests)
if __name__ == "__main__":
    import json
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line:
            continue
        res = parse(line)
        print("Parsed:", res)
