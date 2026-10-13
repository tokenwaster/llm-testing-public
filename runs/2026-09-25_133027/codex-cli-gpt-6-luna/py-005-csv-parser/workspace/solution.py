def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    records: list[list[str]] = []
    row: list[str] = []
    field: list[str] = []
    i = 0
    n = len(text)

    while i < n:
        if not field and not row and text[i] == '"':
            i += 1
            quoted = True
            while quoted:
                if i >= n:
                    raise ValueError("unclosed quoted field")
                char = text[i]
                if char == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        field.append('"')
                        i += 2
                    else:
                        quoted = False
                        i += 1
                else:
                    field.append(char)
                    i += 1
            if i < n and text[i] not in ",\r\n":
                raise ValueError("invalid character after closing quote")
        else:
            while i < n and text[i] not in ",\r\n":
                field.append(text[i])
                i += 1

        row.append("".join(field))
        field.clear()

        if i >= n:
            records.append(row)
            break

        if text[i] == ",":
            i += 1
            if i == n:
                row.append("")
                records.append(row)
            continue

        if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
            i += 2
        else:
            i += 1
        records.append(row)
        row = []
        if i == n:
            break

    return records
