def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    rows: list[list[str]] = []
    row: list[str] = []
    field: list[str] = []
    state = "start"
    record_pending = False
    i = 0

    while i < len(text):
        char = text[i]

        if state == "quoted":
            if char == '"':
                if i + 1 < len(text) and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                state = "after_quote"
            else:
                field.append(char)
            i += 1
            continue

        if state == "after_quote":
            if char == ",":
                row.append("".join(field))
                field = []
                state = "start"
                record_pending = True
                i += 1
                continue
            if char == "\n" or (char == "\r" and i + 1 < len(text) and text[i + 1] == "\n"):
                row.append("".join(field))
                rows.append(row)
                row = []
                field = []
                state = "start"
                record_pending = False
                i += 2 if char == "\r" else 1
                continue
            raise ValueError("Unexpected character after closing quote")

        if state == "start":
            if char == '"':
                state = "quoted"
                record_pending = True
                i += 1
                continue
            if char == ",":
                row.append("")
                record_pending = True
                i += 1
                continue
            if char == "\n" or (char == "\r" and i + 1 < len(text) and text[i + 1] == "\n"):
                row.append("")
                rows.append(row)
                row = []
                field = []
                record_pending = False
                i += 2 if char == "\r" else 1
                continue
            field.append(char)
            state = "unquoted"
            record_pending = True
            i += 1
            continue

        # Unquoted field
        if char == ",":
            row.append("".join(field))
            field = []
            state = "start"
            record_pending = True
            i += 1
            continue
        if char == "\n" or (char == "\r" and i + 1 < len(text) and text[i + 1] == "\n"):
            row.append("".join(field))
            rows.append(row)
            row = []
            field = []
            state = "start"
            record_pending = False
            i += 2 if char == "\r" else 1
            continue
        field.append(char)
        i += 1

    if state == "quoted":
        raise ValueError("Unclosed quoted field")

    if record_pending:
        row.append("".join(field))
        rows.append(row)

    return rows
