def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    row: list[str] = []
    field: list[str] = []
    at_field_start = True
    in_quotes = False
    after_close = False
    in_record = False
    i = 0
    n = len(text)

    while i < n:
        c = text[i]
        in_record = True

        if in_quotes:
            if c != '"':
                field.append(c)
            elif i + 1 < n and text[i + 1] == '"':
                field.append('"')
                i += 1
            else:
                in_quotes = False
                after_close = True
            i += 1
            continue

        newline = c == '\n' or (c == '\r' and i + 1 < n and text[i + 1] == '\n')
        if newline:
            row.append(''.join(field))
            records.append(row)
            row, field = [], []
            at_field_start = True
            after_close = False
            in_record = False
            i += 2 if c == '\r' else 1
            continue

        if c == ',':
            row.append(''.join(field))
            field = []
            at_field_start = True
            after_close = False
            i += 1
            continue

        if after_close:
            raise ValueError(f"unexpected character {c!r} after closing quote")

        if c == '"' and at_field_start:
            in_quotes = True
        else:
            field.append(c)
        at_field_start = False
        i += 1

    if in_quotes:
        raise ValueError("unterminated quoted field")
    if in_record:
        row.append(''.join(field))
        records.append(row)
    return records
