def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    state = "start"
    i = 0
    ended_with_newline = False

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
            ended_with_newline = False
            i += 1
            continue

        if char == "\n" or (char == "\r" and i + 1 < len(text) and text[i + 1] == "\n"):
            record.append("".join(field))
            records.append(record)
            record = []
            field = []
            state = "start"
            ended_with_newline = True
            i += 2 if char == "\r" else 1
            continue

        if state == "closed":
            raise ValueError("Unexpected character after closing quote")

        if state == "start" and char == '"':
            state = "quoted"
        else:
            field.append(char)
            state = "unquoted"

        ended_with_newline = False
        i += 1

    if state == "quoted":
        raise ValueError("Unclosed quoted field")

    if not ended_with_newline:
        record.append("".join(field))
        records.append(record)

    return records
