def parse(text: str):
    if not isinstance(text, str):
        return None

    class _ParseError(Exception):
        pass

    _UNSET = object()

    class _Parser:
        def __init__(self, s):
            self.text = s
            self.n = len(s)
            self.pos = 0

        def skip_ws(self):
            text = self.text
            n = self.n
            pos = self.pos
            while pos < n and text[pos] in " \t\n\r":
                pos += 1
            self.pos = pos

        def parse_string(self):
            self.pos += 1
            parts = []
            text = self.text
            n = self.n
            while self.pos < n:
                c = text[self.pos]
                if c == '"':
                    self.pos += 1
                    return "".join(parts)
                if c == "\\":
                    self.pos += 1
                    if self.pos >= n:
                        raise _ParseError()
                    esc = text[self.pos]
                    self.pos += 1
                    if esc == '"':
                        parts.append('"')
                    elif esc == "\\":
                        parts.append("\\")
                    elif esc == "/":
                        parts.append("/")
                    elif esc == "b":
                        parts.append("\b")
                    elif esc == "f":
                        parts.append("\f")
                    elif esc == "n":
                        parts.append("\n")
                    elif esc == "r":
                        parts.append("\r")
                    elif esc == "t":
                        parts.append("\t")
                    elif esc == "u":
                        if self.pos + 4 > n:
                            raise _ParseError()
                        hex_digits = text[self.pos:self.pos + 4]
                        for ch in hex_digits:
                            if ch not in "0123456789abcdefABCDEF":
                                raise _ParseError()
                        code = int(hex_digits, 16)
                        self.pos += 4
                        if 0xD800 <= code <= 0xDBFF:
                            if self.pos + 6 <= n and text[self.pos:self.pos + 2] == "\\u":
                                hex2 = text[self.pos + 2:self.pos + 6]
                                if all(ch in "0123456789abcdefABCDEF" for ch in hex2):
                                    code2 = int(hex2, 16)
                                    if 0xDC00 <= code2 <= 0xDFFF:
                                        combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                        parts.append(chr(combined))
                                        self.pos += 6
                                        continue
                            parts.append(chr(code))
                        else:
                            parts.append(chr(code))
                    else:
                        raise _ParseError()
                elif ord(c) < 0x20:
                    raise _ParseError()
                else:
                    parts.append(c)
                    self.pos += 1
            raise _ParseError()

        def parse_number(self):
            text = self.text
            n = self.n
            start = self.pos
            if self.pos < n and text[self.pos] == "-":
                self.pos += 1
                if self.pos >= n:
                    raise _ParseError()
            if self.pos >= n:
                raise _ParseError()
            if text[self.pos] == "0":
                self.pos += 1
                if self.pos < n and "0" <= text[self.pos] <= "9":
                    raise _ParseError()
            elif "1" <= text[self.pos] <= "9":
                while self.pos < n and "0" <= text[self.pos] <= "9":
                    self.pos += 1
            else:
                raise _ParseError()
            is_float = False
            if self.pos < n and text[self.pos] == ".":
                is_float = True
                self.pos += 1
                if self.pos >= n or not ("0" <= text[self.pos] <= "9"):
                    raise _ParseError()
                while self.pos < n and "0" <= text[self.pos] <= "9":
                    self.pos += 1
            if self.pos < n and text[self.pos] in "eE":
                is_float = True
                self.pos += 1
                if self.pos < n and text[self.pos] in "+-":
                    self.pos += 1
                if self.pos >= n or not ("0" <= text[self.pos] <= "9"):
                    raise _ParseError()
                while self.pos < n and "0" <= text[self.pos] <= "9":
                    self.pos += 1
            num_str = text[start:self.pos]
            try:
                return float(num_str) if is_float else int(num_str)
            except Exception:
                raise _ParseError()

        def parse_literal(self, word, value):
            if self.text.startswith(word, self.pos):
                self.pos += len(word)
                return value
            raise _ParseError()

        def parse_primitive(self):
            if self.pos >= self.n:
                raise _ParseError()
            c = self.text[self.pos]
            if c == '"':
                return self.parse_string()
            if c == "-" or "0" <= c <= "9":
                return self.parse_number()
            if c == "t":
                return self.parse_literal("true", True)
            if c == "f":
                return self.parse_literal("false", False)
            if c == "n":
                return self.parse_literal("null", None)
            raise _ParseError()

        def parse_document(self):
            stack = []
            completed = _UNSET
            while True:
                self.skip_ws()
                if completed is not _UNSET:
                    if not stack:
                        break
                    parent = stack[-1]
                    if parent[0] == "array":
                        parent[1].append(completed)
                        parent[2] = "sep"
                    else:
                        parent[1][parent[3]] = completed
                        parent[3] = None
                        parent[2] = "sep"
                    completed = _UNSET
                    continue
                if self.pos >= self.n:
                    raise _ParseError()
                if not stack:
                    c = self.text[self.pos]
                    if c == "{":
                        self.pos += 1
                        stack.append(["object", {}, "first_key", None])
                        continue
                    if c == "[":
                        self.pos += 1
                        stack.append(["array", [], "first", None])
                        continue
                    completed = self.parse_primitive()
                    continue
                top = stack[-1]
                kind = top[0]
                state = top[2]
                c = self.text[self.pos]
                if kind == "array":
                    if state == "first":
                        if c == "]":
                            self.pos += 1
                            completed = top[1]
                            stack.pop()
                            continue
                        if c == "{":
                            self.pos += 1
                            stack.append(["object", {}, "first_key", None])
                            continue
                        if c == "[":
                            self.pos += 1
                            stack.append(["array", [], "first", None])
                            continue
                        completed = self.parse_primitive()
                        continue
                    if state == "value":
                        if c == "{":
                            self.pos += 1
                            stack.append(["object", {}, "first_key", None])
                            continue
                        if c == "[":
                            self.pos += 1
                            stack.append(["array", [], "first", None])
                            continue
                        completed = self.parse_primitive()
                        continue
                    if state == "sep":
                        if c == ",":
                            self.pos += 1
                            top[2] = "value"
                            continue
                        if c == "]":
                            self.pos += 1
                            completed = top[1]
                            stack.pop()
                            continue
                        raise _ParseError()
                    raise _ParseError()
                else:
                    if state == "first_key":
                        if c == "}":
                            self.pos += 1
                            completed = top[1]
                            stack.pop()
                            continue
                        if c != '"':
                            raise _ParseError()
                        key = self.parse_string()
                        top[3] = key
                        top[2] = "colon"
                        continue
                    if state == "key":
                        if c != '"':
                            raise _ParseError()
                        key = self.parse_string()
                        top[3] = key
                        top[2] = "colon"
                        continue
                    if state == "colon":
                        if c != ":":
                            raise _ParseError()
                        self.pos += 1
                        top[2] = "value"
                        continue
                    if state == "value":
                        if c == "{":
                            self.pos += 1
                            stack.append(["object", {}, "first_key", None])
                            continue
                        if c == "[":
                            self.pos += 1
                            stack.append(["array", [], "first", None])
                            continue
                        completed = self.parse_primitive()
                        continue
                    if state == "sep":
                        if c == ",":
                            self.pos += 1
                            top[2] = "key"
                            continue
                        if c == "}":
                            self.pos += 1
                            completed = top[1]
                            stack.pop()
                            continue
                        raise _ParseError()
                    raise _ParseError()
            self.skip_ws()
            if self.pos != self.n:
                raise _ParseError()
            return completed

    try:
        return _Parser(text).parse_document()
    except _ParseError:
        return None
    except Exception:
        return None
