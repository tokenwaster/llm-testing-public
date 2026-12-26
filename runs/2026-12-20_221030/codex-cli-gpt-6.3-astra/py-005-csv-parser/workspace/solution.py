def parse_csv(text: str) -> list[list[str]]:
    rows = []
    row = []
    i = 0
    n = len(text)

    if not text:
        return []

    while True:
        if i < n and text[i] == '"':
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

            row.append("".join(field))
        else:
            start = i
            while i < n and text[i] not in ",\n" and not text.startswith("\r\n", i):
                i += 1
            row.append(text[start:i])

        if i == n:
            rows.append(row)
            break

        if text[i] == ",":
            i += 1
        elif text[i] == "\n" or text.startswith("\r\n", i):
            rows.append(row)
            row = []
            i += 2 if text[i] == "\r" else 1
            if i == n:
                break
        else:
            raise ValueError("Unexpected character after closing quote")

    return rows
