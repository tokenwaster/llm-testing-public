def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    state = "start"
    i = 0

    while i < len(text):
        char = text[i]

        if state == "quoted":
            if char == '"':
                if i + 1 < len(text) and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                state = "closed"
            else:
                field.append(char)
            i += 1
            continue

        if char == ",":
            record.append("".join(field))
            field = []
            state = "start"
            i += 1
            continue

        if char == "\n" or (char == "\r" and i + 1 < len(text) and text[i + 1] == "\n"):
            record.append("".join(field))
            records.append(record)
            record = []
            field = []
            state = "start"
            i += 2 if char == "\r" else 1
            continue

        if state == "closed":
            raise ValueError("Unexpected character after closing quote")

        if state == "start" and char == '"':
            state = "quoted"
        else:
            field.append(char)
            state = "unquoted"
        i += 1

    if state == "quoted":
        raise ValueError("Unclosed quoted field")

    if text and (record or field or state != "start" or text[-1] not in "\n"):
        if not (text.endswith("\n") and not record and not field):
            record.append("".join(field))
            records.append(record)

    return records
