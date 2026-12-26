def parse_csv(text: str) -> list[list[str]]:
    records = []
    record = []
    n = len(text)
    i = 0

    if n == 0:
        return records

    while True:
        # Parse one field starting at position i.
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
            field = "".join(parts)
            if i < n and text[i] != ',' and text[i] != '\n' and not text.startswith('\r\n', i):
                raise ValueError("unexpected character after closing quote")
        else:
            start = i
            while i < n and text[i] != ',' and text[i] != '\n' and not text.startswith('\r\n', i):
                i += 1
            field = text[start:i]

        record.append(field)

        if i < n and text[i] == ',':
            i += 1
            continue

        records.append(record)
        record = []

        if i >= n:
            break
        i += 2 if text[i] == '\r' else 1
        if i >= n:
            break

    return records
