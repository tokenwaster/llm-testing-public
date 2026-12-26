def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    i = 0

    def parse_quoted(i):
        i += 1
        out = []
        while True:
            if i >= n:
                raise ValueError("unterminated quoted field")
            c = text[i]
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    out.append('"')
                    i += 2
                else:
                    i += 1
                    if i < n:
                        nxt = text[i]
                        if nxt not in (',', '\n') and not (nxt == '\r' and i + 1 < n and text[i + 1] == '\n'):
                            raise ValueError("invalid characters after closing quote")
                    return ''.join(out), i
            else:
                out.append(c)
                i += 1

    def parse_unquoted(i):
        out = []
        while i < n:
            c = text[i]
            if c == ',' or c == '\n':
                break
            if c == '\r' and i + 1 < n and text[i + 1] == '\n':
                break
            out.append(c)
            i += 1
        return ''.join(out), i

    def parse_record(i):
        fields = []
        while True:
            if i < n and text[i] == '"':
                value, i = parse_quoted(i)
            else:
                value, i = parse_unquoted(i)
            fields.append(value)

            if i >= n:
                return fields, i, False
            if text[i] == ',':
                i += 1
                continue
            elif text[i] == '\n':
                return fields, i, True
            elif text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                return fields, i, True
            else:
                raise ValueError("invalid delimiter")

    records = []
    while i < n:
        # A trailing newline at the very end does not create an extra record.
        if i < n and (text[i] == '\n' or (text[i] == '\r' and i + 1 < n and text[i + 1] == '\n')):
            nl_len = 1 if text[i] == '\n' else 2
            if i + nl_len >= n:
                break

        fields, i, ended = parse_record(i)
        records.append(fields)

        if ended:
            if text[i] == '\n':
                i += 1
            else:
                i += 2

    return records
