def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []

    state = "start"
    record_started = False
    i = 0
    n = len(text)

    def newline_length(index: int) -> int:
        if text[index] == "\n":
            return 1
        if text[index] == "\r" and index + 1 < n and text[index + 1] == "\n":
            return 2
        return 0

    while i < n:
        char = text[i]

        if state == "quoted":
            if char == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    state = "after_quote"
                    i += 1
            else:
                field.append(char)
                i += 1
            continue

        if state == "after_quote":
            if char == ",":
                record.append("".join(field))
                field = []
                state = "start"
                record_started = True
                i += 1
                continue

            separator_length = newline_length(i)
            if separator_length:
                record.append("".join(field))
                records.append(record)
                record = []
                field = []
                state = "start"
                record_started = False
                i += separator_length
                continue

            raise ValueError(
                f"Unexpected character after closing quote at index {i}"
            )

        if char == ",":
            record.append("".join(field))
            field = []
            state = "start"
            record_started = True
            i += 1
            continue

        separator_length = newline_length(i)
        if separator_length:
            record.append("".join(field))
            records.append(record)
            record = []
            field = []
            state = "start"
            record_started = False
            i += separator_length
            continue

        if state == "start" and char == '"':
            state = "quoted"
            record_started = True
            i += 1
            continue

        field.append(char)
        state = "unquoted"
        record_started = True
        i += 1

    if state == "quoted":
        raise ValueError("Unterminated quoted field")

    if record_started:
        record.append("".join(field))
        records.append(record)

    return records
