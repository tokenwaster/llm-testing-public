def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    # START: at the beginning of a field; UNQUOTED: inside an unquoted field;
    # QUOTED: inside a quoted field; AFTER_QUOTE: just closed a quoted field.
    state = "START"
    i = 0
    n = len(text)

    def finish_record() -> None:
        nonlocal record, field, state
        record.append("".join(field))
        field = []
        records.append(record)
        record = []
        state = "START"

    while i < n:
        ch = text[i]
        if state == "START":
            if ch == '"':
                state = "QUOTED"
                i += 1
            elif ch == ",":
                record.append("")
                i += 1
            elif ch == "\n" or ch == "\r":
                finish_record()
                i += 1
                if ch == "\r" and i < n and text[i] == "\n":
                    i += 1
            else:
                field.append(ch)
                state = "UNQUOTED"
                i += 1
        elif state == "UNQUOTED":
            if ch == ",":
                record.append("".join(field))
                field = []
                state = "START"
                i += 1
            elif ch == "\n" or ch == "\r":
                finish_record()
                i += 1
                if ch == "\r" and i < n and text[i] == "\n":
                    i += 1
            else:
                field.append(ch)
                i += 1
        elif state == "QUOTED":
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    state = "AFTER_QUOTE"
                    i += 1
            else:
                field.append(ch)
                i += 1
        else:  # AFTER_QUOTE
            if ch == ",":
                record.append("".join(field))
                field = []
                state = "START"
                i += 1
            elif ch == "\n" or ch == "\r":
                finish_record()
                i += 1
                if ch == "\r" and i < n and text[i] == "\n":
                    i += 1
            else:
                raise ValueError(
                    f"malformed CSV: unexpected character {ch!r} after closing quote"
                )

    if state == "QUOTED":
        raise ValueError("malformed CSV: unterminated quoted field")
    if state == "AFTER_QUOTE" or state == "UNQUOTED":
        record.append("".join(field))
        records.append(record)
    elif state == "START" and (record or field):
        record.append("".join(field))
        records.append(record)
    return records
