def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    record: list[str] = []
    i = 0
    n = len(text)

    if n == 0:
        return records

    while True:
        if i < n and text[i] == '"':
            i += 1
            parts = []
            while True:
                j = text.find('"', i)
                if j == -1:
                    raise ValueError("unterminated quoted field")
                parts.append(text[i:j])
                if j + 1 < n and text[j + 1] == '"':
                    parts.append('"')
                    i = j + 2
                else:
                    i = j + 1
                    break
            record.append("".join(parts))
            if i < n and text[i] != ',' and text[i] != '\n' and not text.startswith('\r\n', i):
                raise ValueError("unexpected character after closing quote")
        else:
            start = i
            while i < n and text[i] != ',' and text[i] != '\n' and not text.startswith('\r\n', i):
                i += 1
            record.append(text[start:i])

        if i < n and text[i] == ',':
            i += 1
            continue

        records.append(record)
        record = []
        if i < n:
            i += 2 if text[i] == '\r' else 1
        if i >= n:
            return records
