def parse_csv(text: str) -> list[list[str]]:
    records: list[list[str]] = []
    i = 0
    n = len(text)

    while i < n:
        record: list[str] = []

        while True:
            if i < n and text[i] == '"':
                i += 1
                field: list[str] = []

                while i < n:
                    char = text[i]
                    i += 1
                    if char != '"':
                        field.append(char)
                    elif i < n and text[i] == '"':
                        field.append('"')
                        i += 1
                    else:
                        break
                else:
                    raise ValueError("Unclosed quoted field")

                record.append("".join(field))
            else:
                start = i
                while (
                    i < n
                    and text[i] not in ",\n"
                    and not text.startswith("\r\n", i)
                ):
                    i += 1
                record.append(text[start:i])

            if i == n:
                break
            if text[i] == ",":
                i += 1
                continue
            if text[i] == "\n":
                i += 1
                break
            if text.startswith("\r\n", i):
                i += 2
                break
            raise ValueError("Unexpected character after closing quote")

        records.append(record)

    return records
