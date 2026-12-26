def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    records = []
    record = []
    n = len(text)
    i = 0

    while True:
        if i < n and text[i] == '"':
            # Parse a quoted field.
            i += 1
            field = []

            while i < n:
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
            else:
                raise ValueError("Unclosed quoted field")

            if (
                i < n
                and text[i] not in ",\n"
                and not text.startswith("\r\n", i)
            ):
                raise ValueError("Unexpected character after closing quote")

            record.append("".join(field))
        else:
            # Parse an unquoted field, treating quotes as literal characters.
            start = i
            while (
                i < n
                and text[i] not in ",\n"
                and not text.startswith("\r\n", i)
            ):
                i += 1
            record.append(text[start:i])

        if i == n:
            records.append(record)
            break

        if text[i] == ",":
            i += 1
        else:
            # Consume the record separator (LF or CRLF).
            records.append(record)
            record = []
            i += 2 if text[i] == "\r" else 1

            if i == n:
                break

    return records
