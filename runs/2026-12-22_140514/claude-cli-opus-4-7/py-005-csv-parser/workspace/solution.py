def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []
    records: list[list[str]] = []
    field: list[str] = []
    record: list[str] = []
    i = 0
    n = len(text)
    in_quotes = False
    field_started = False
    quoted_field = False
    closed_quote = False

    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                in_quotes = False
                closed_quote = True
                i += 1
                continue
            field.append(c)
            i += 1
            continue
        else:
            if not field_started and c == '"':
                field_started = True
                quoted_field = True
                in_quotes = True
                i += 1
                continue
            if c == ',':
                record.append(''.join(field))
                field = []
                field_started = False
                quoted_field = False
                closed_quote = False
                i += 1
                continue
            if c == '\n' or c == '\r':
                if c == '\r' and i + 1 < n and text[i + 1] == '\n':
                    i += 2
                else:
                    i += 1
                record.append(''.join(field))
                records.append(record)
                record = []
                field = []
                field_started = False
                quoted_field = False
                closed_quote = False
                continue
            if quoted_field and closed_quote:
                raise ValueError("unexpected character after closing quote")
            field_started = True
            field.append(c)
            i += 1

    if in_quotes:
        raise ValueError("unterminated quoted field")

    if field_started or record:
        record.append(''.join(field))
        records.append(record)

    return records
