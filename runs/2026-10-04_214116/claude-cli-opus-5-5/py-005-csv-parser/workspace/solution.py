def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    n = len(text)
    if n == 0:
        return records

    i = 0
    while True:
        fields: list[str] = []
        at_eof = False
        while True:
            # Parse one field
            if i < n and text[i] == '"':
                i += 1
                buf = []
                while True:
                    if i >= n:
                        raise ValueError("unterminated quoted field")
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            break
                    else:
                        buf.append(c)
                        i += 1
                fields.append("".join(buf))
                # After closing quote: must be comma, newline, or EOF
                if i >= n:
                    at_eof = True
                    break
                c = text[i]
                if c == ',':
                    i += 1
                    continue
                if c == '\n':
                    i += 1
                    break
                if c == '\r' and i + 1 < n and text[i + 1] == '\n':
                    i += 2
                    break
                raise ValueError(f"unexpected character after closing quote at {i}")
            else:
                start = i
                while i < n:
                    c = text[i]
                    if c == ',' or c == '\n':
                        break
                    if c == '\r' and i + 1 < n and text[i + 1] == '\n':
                        break
                    i += 1
                fields.append(text[start:i])
                if i >= n:
                    at_eof = True
                    break
                c = text[i]
                if c == ',':
                    i += 1
                    continue
                if c == '\n':
                    i += 1
                    break
                # \r\n
                i += 2
                break

        records.append(fields)
        if at_eof or i >= n:
            break

    return records
