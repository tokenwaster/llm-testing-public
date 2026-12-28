def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    i = 0
    records: list[list[str]] = []

    while i < n:
        record: list[str] = []

        while True:
            field: list[str] = []

            if i < n and text[i] == '"':
                i += 1
                closed = False

                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            field.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        field.append(ch)
                        i += 1

                if not closed:
                    raise ValueError("Unclosed quoted field")

                record.append("".join(field))

                if i == n:
                    records.append(record)
                    return records

                if text[i] == ',':
                    i += 1
                    continue

                if text[i] == '\n':
                    i += 1
                    records.append(record)
                    break

                if text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                    i += 2
                    records.append(record)
                    break

                raise ValueError("Invalid character after closing quote")

            else:
                while i < n:
                    ch = text[i]

                    if ch == ',' or ch == '\n':
                        break

                    if ch == '\r' and i + 1 < n and text[i + 1] == '\n':
                        break

                    field.append(ch)
                    i += 1

                record.append("".join(field))

                if i == n:
                    records.append(record)
                    return records

                if text[i] == ',':
                    i += 1
                    continue

                if text[i] == '\n':
                    i += 1
                    records.append(record)
                    break

                if text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                    i += 2
                    records.append(record)
                    break

                raise ValueError("Invalid input")

    return records
