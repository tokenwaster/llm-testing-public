def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    records = []
    record = []
    field = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] == '"' and not field:
            i += 1
            while True:
                if i >= n:
                    raise ValueError("Unclosed quoted field")
                if text[i] == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        field.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    field.append(text[i])
                    i += 1

            if i < n and text[i] not in (",", "\n") and not (
                text[i] == "\r" and i + 1 < n and text[i + 1] == "\n"
            ):
                raise ValueError("Unexpected character after closing quote")

        while i < n:
            char = text[i]
            if char == ",":
                record.append("".join(field))
                field = []
                i += 1
                break
            if char == "\n" or (
                char == "\r" and i + 1 < n and text[i + 1] == "\n"
            ):
                record.append("".join(field))
                records.append(record)
                record = []
                field = []
                i += 2 if char == "\r" else 1
                break
            field.append(char)
            i += 1
        else:
            record.append("".join(field))
            records.append(record)
            return records

    if record:
        record.append("".join(field))
        records.append(record)

    return records
