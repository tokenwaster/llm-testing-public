def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    i = 0

    def parse_field(pos: int):
        if pos >= n:
            return "", pos

        if text[pos] != '"':
            start = pos
            while pos < n:
                ch = text[pos]
                if ch == ',':
                    break
                if ch == '\n':
                    break
                if ch == '\r' and pos + 1 < n and text[pos + 1] == '\n':
                    break
                pos += 1
            return text[start:pos], pos

        pos += 1
        chars = []

        while True:
            if pos >= n:
                raise ValueError("Unterminated quoted field")

            ch = text[pos]
            if ch == '"':
                if pos + 1 < n and text[pos + 1] == '"':
                    chars.append('"')
                    pos += 2
                else:
                    pos += 1
                    break
            else:
                chars.append(ch)
                pos += 1

        if pos < n:
            ch = text[pos]
            if ch == ',':
                return ''.join(chars), pos
            if ch == '\n':
                return ''.join(chars), pos
            if ch == '\r' and pos + 1 < n and text[pos + 1] == '\n':
                return ''.join(chars), pos
            raise ValueError("Unexpected character after closing quote")

        return ''.join(chars), pos

    records = []

    while i < n:
        record = []

        field, i = parse_field(i)
        record.append(field)

        while i < n and text[i] == ',':
            i += 1
            field, i = parse_field(i)
            record.append(field)

        if i < n:
            if text[i] == '\n':
                i += 1
            elif text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                i += 2
            else:
                raise ValueError("Unexpected character after field")

        records.append(record)

    return records
