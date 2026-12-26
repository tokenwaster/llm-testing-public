def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    # Normalize line endings: convert \r\n and lone \r to \n
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    records = []
    i = 0
    n = len(text)

    while i < n:
        record = []
        while True:
            field, i = _parse_field(text, i, n)
            record.append(field)
            if i >= n:
                break
            ch = text[i]
            if ch == ',':
                i += 1
                continue
            elif ch == '\n':
                i += 1
                break
            else:
                raise ValueError(f"Unexpected character '{ch}' at position {i}")

        records.append(record)

    return records


def _parse_field(text, i, n):
    if i >= n:
        return '', i

    if text[i] == '"':
        # Quoted field
        i += 1  # skip opening quote
        field = []
        found_close = False
        while i < n:
            if text[i] == '"':
                if i + 1 < n and text[i + 1] == '"':
                    # Escaped double quote
                    field.append('"')
                    i += 2
                else:
                    # Closing quote
                    i += 1
                    found_close = True
                    break
            else:
                field.append(text[i])
                i += 1
        if not found_close:
            raise ValueError("Unclosed quote")
        return ''.join(field), i
    else:
        # Unquoted field
        field = []
        while i < n and text[i] != ',' and text[i] != '\n':
            field.append(text[i])
            i += 1
        return ''.join(field), i
