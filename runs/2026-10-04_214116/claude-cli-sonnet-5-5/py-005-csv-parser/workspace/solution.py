def parse_csv(text: str) -> list[list[str]]:
    records = []
    n = len(text)
    if n == 0:
        return records
    i = 0
    while i < n:
        record = []
        while True:
            # parse one field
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
                record.append("".join(buf))
                # after closing quote
                if i >= n:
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
                raise ValueError("unexpected character after closing quote")
            else:
                start = i
                while i < n and text[i] not in ',\r\n':
                    i += 1
                # a bare '\r' not followed by '\n' is treated as literal
                while i < n and text[i] == '\r' and not (i + 1 < n and text[i + 1] == '\n'):
                    i += 1
                    while i < n and text[i] not in ',\r\n':
                        i += 1
                record.append(text[start:i])
                if i >= n:
                    break
                c = text[i]
                if c == ',':
                    i += 1
                    if i >= n:
                        record.append("")
                        break
                    continue
                if c == '\n':
                    i += 1
                    break
                i += 2  # \r\n
                break
        records.append(record)
    return records
