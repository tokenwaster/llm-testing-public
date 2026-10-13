def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] == '"':
            # Quotes are special only at the start of a field.
            if field:
                field.append('"')
                i += 1
                continue

            i += 1
            while True:
                if i >= n:
                    raise ValueError("Unclosed quoted field")

                char = text[i]
                if char == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        field.append('"')
                        i += 2
                    else:
                        i += 1
                        if i < n and text[i] not in ",\r\n":
                            raise ValueError("Unexpected character after closing quote")
                        break
                else:
                    field.append(char)
                    i += 1

            # The closing quote was consumed; process the delimiter below.
            if i >= n:
                record.append("".join(field))
                records.append(record)
                return records
            if text[i] == ",":
                record.append("".join(field))
                field = []
                i += 1
            else:
                if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    i += 2
                else:
                    i += 1
                record.append("".join(field))
                records.append(record)
                record = []
                field = []
                if i == n:
                    return records
        elif text[i] == ",":
            record.append("".join(field))
            field = []
            i += 1
        elif text[i] in "\r\n":
            if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                i += 2
            else:
                i += 1
            record.append("".join(field))
            records.append(record)
            record = []
            field = []
            if i == n:
                return records
        else:
            field.append(text[i])
            i += 1

    record.append("".join(field))
    records.append(record)
    return records
