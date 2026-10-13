def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    n = len(text)
    if n == 0:
        return records

    def is_newline(pos: int) -> bool:
        if pos >= n:
            return False
        if text[pos] == "\n":
            return True
        return text[pos] == "\r" and pos + 1 < n and text[pos + 1] == "\n"

    i = 0
    record: list[str] = []
    while True:
        # Parse one field starting at i.
        if i < n and text[i] == '"':
            i += 1
            buf: list[str] = []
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
            field = "".join(buf)
            if i < n and text[i] != "," and not is_newline(i):
                raise ValueError("unexpected character after closing quote")
        else:
            start = i
            while i < n and text[i] != "," and not is_newline(i):
                i += 1
            field = text[start:i]
        record.append(field)

        if i >= n:
            records.append(record)
            break
        if text[i] == ",":
            i += 1
            continue
        # Newline: end of record.
        i += 2 if text[i] == "\r" else 1
        records.append(record)
        if i >= n:
            break
        record = []
    return records
