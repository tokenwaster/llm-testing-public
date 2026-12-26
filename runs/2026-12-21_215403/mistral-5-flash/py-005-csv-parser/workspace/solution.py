def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    state = "start"  # start, unquoted, quoted, or after_quote
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]

        if state == "quoted":
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    state = "after_quote"
                    i += 1
            else:
                # Newlines inside quoted fields are preserved literally.
                field.append(ch)
                i += 1
            continue

        newline_length = 0
        if ch == "\n":
            newline_length = 1
        elif ch == "\r" and i + 1 < n and text[i + 1] == "\n":
            newline_length = 2

        if state == "after_quote":
            if ch == ",":
                record.append("".join(field))
                field = []
                state = "start"
                i += 1
            elif newline_length:
                record.append("".join(field))
                records.append(record)
                record = []
                field = []
                state = "start"
                i += newline_length
            else:
                raise ValueError("unexpected character after closing quote")
            continue

        if ch == ",":
            record.append("".join(field))
            field = []
            state = "start"
            i += 1
        elif newline_length:
            record.append("".join(field))
            records.append(record)
            record = []
            field = []
            state = "start"
            i += newline_length
        elif state == "start" and ch == '"':
            state = "quoted"
            i += 1
        else:
            # In an unquoted field, quotes are ordinary characters.
            field.append(ch)
            state = "unquoted"
            i += 1

    if state == "quoted":
        raise ValueError("unclosed quoted field")

    # Avoid adding a record after a trailing newline, but retain a final
    # empty field when the input ends with a comma.
    if state != "start" or record or field:
        record.append("".join(field))
        records.append(record)

    return records
