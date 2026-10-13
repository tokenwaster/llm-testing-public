def parse_csv(text: str) -> list[list[str]]:
    # Remove trailing newlines so a final empty record is not created
    text = text.rstrip('\r\n')
    n = len(text)
    records: list[list[str]] = []
    current_row: list[str] = []
    current_field_chars: list[str] = []
    in_quoted = False
    field_started = False
    i = 0

    while i < n:
        c = text[i]
        if in_quoted:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    current_field_chars.append('"')
                    i += 2
                    continue
                # closing quote
                if i + 1 < n:
                    nxt = text[i + 1]
                    if nxt != ',' and nxt != '\r' and nxt != '\n':
                        raise ValueError('Invalid character after closing quote')
                in_quoted = False
                i += 1
                continue
            else:
                current_field_chars.append(c)
                i += 1
                continue
        else:
            if c == ',':
                current_row.append(''.join(current_field_chars))
                current_field_chars = []
                field_started = False
                i += 1
                continue
            if c == '\r':
                if i + 1 < n and text[i + 1] == '\n':
                    current_row.append(''.join(current_field_chars))
                    records.append(current_row)
                    current_row = []
                    current_field_chars = []
                    field_started = False
                    i += 2
                    continue
                current_row.append(''.join(current_field_chars))
                records.append(current_row)
                current_row = []
                current_field_chars = []
                field_started = False
                i += 1
                continue
            if c == '\n':
                current_row.append(''.join(current_field_chars))
                records.append(current_row)
                current_row = []
                current_field_chars = []
                field_started = False
                i += 1
                continue
            if c == '"':
                if not field_started:
                    in_quoted = True
                    field_started = True
                    i += 1
                    continue
                current_field_chars.append(c)
                i += 1
                continue
            # ordinary character
            if not field_started:
                field_started = True
            current_field_chars.append(c)
            i += 1
            continue

    if in_quoted:
        raise ValueError('Unclosed quote')

    if field_started or current_row:
        current_row.append(''.join(current_field_chars))
        records.append(current_row)

    return records
