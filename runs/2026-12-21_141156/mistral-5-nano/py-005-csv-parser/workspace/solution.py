def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text without using a parsing library."""
    if text == "":
        return []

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
                # Commas and newlines inside quotes are preserved literally.
                field.append(ch)
                i += 1
            continue

        is_crlf = ch == "\r" and i + 1 < n and text[i + 1] == "\n"

        if state == "after_quote" and ch != "," and ch != "\n" and not is_crlf:
            raise ValueError("unexpected character after closing quote")

        if state == "start" and ch == '"':
            state = "quoted"
            i += 1
            continue

        if ch == ",":
            record.append("".join(field))
            field = []
            state = "start"
            i += 1
            continue

        if ch == "\n" or is_crlf:
            record.append("".join(field))
            records.append(record)
            record = []
            field = []
            state = "start"
            i += 2 if is_crlf else 1
            continue

        # Quotes in an unquoted field are ordinary characters.
        field.append(ch)
        state = "unquoted"
        i += 1

    if state == "quoted":
        raise ValueError("unterminated quoted field")

    if state == "start":
        # A trailing comma requires a final empty field, while a trailing
        # record separator must not create an additional record.
        if record:
            record.append("")
            records.append(record)
    else:
        record.append("".join(field))
        records.append(record)

    return records
