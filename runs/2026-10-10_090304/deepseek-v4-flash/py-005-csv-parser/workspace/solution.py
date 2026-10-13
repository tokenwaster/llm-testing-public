def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    i = 0
    records = []

    def parse_field(pos):
        if pos >= n:
            return "", pos, "EOF"

        if text[pos] == '"':
            pos += 1
            chars = []
            while True:
                if pos >= n:
                    raise ValueError("unterminated quoted field")

                ch = text[pos]
                if ch == '"':
                    if pos + 1 < n and text[pos + 1] == '"':
                        chars.append('"')
                        pos += 2
                        continue

                    pos += 1
                    if pos >= n:
                        return ''.join(chars), pos, "EOF"

                    ch = text[pos]
                    if ch == ',':
                        return ''.join(chars), pos + 1, "COMMA"
                    if ch == '\n':
                        return ''.join(chars), pos + 1, "RECORD"
                    if ch == '\r' and pos + 1 < n and text[pos + 1] == '\n':
                        return ''.join(chars), pos + 2, "RECORD"

                    raise ValueError("invalid character after closing quote")
                else:
                    if ch == '\r' and pos + 1 < n and text[pos + 1] == '\n':
                        chars.append('\r')
                        chars.append('\n')
                        pos += 2
                    else:
                        chars.append(ch)
                        pos += 1
        else:
            chars = []
            while pos < n:
                ch = text[pos]
                if ch == ',':
                    return ''.join(chars), pos + 1, "COMMA"
                if ch == '\n':
                    return ''.join(chars), pos + 1, "RECORD"
                if ch == '\r':
                    if pos + 1 < n and text[pos + 1] == '\n':
                        return ''.join(chars), pos + 2, "RECORD"
                    chars.append(ch)
                    pos += 1
                else:
                    chars.append(ch)
                    pos += 1
            return ''.join(chars), pos, "EOF"

    while i < n:
        record = []
        while True:
            field, i, term = parse_field(i)
            record.append(field)
            if term == "COMMA":
                continue
            break

        records.append(record)
        if term == "EOF":
            break

    return records
