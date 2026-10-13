def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    rows = []
    i = 0
    n = len(text)

    while i < n:
        row = []
        field = []

        if text[i] == '"':
            i += 1
            while True:
                if i >= n:
                    raise ValueError("Unclosed quoted field")

                char = text[i]
                if char == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        field.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    field.append(char)
                    i += 1

            if i < n and text[i] not in ",\n":
                if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    pass
                else:
                    raise ValueError("Unexpected character after closing quote")
        else:
            while i < n and text[i] not in ",\n":
                if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    break
                field.append(text[i])
                i += 1

        row.append("".join(field))

        while i < n and text[i] == ",":
            i += 1
            field = []

            if i < n and text[i] == '"':
                i += 1
                while True:
                    if i >= n:
                        raise ValueError("Unclosed quoted field")

                    char = text[i]
                    if char == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            field.append('"')
                            i += 2
                        else:
                            i += 1
                            break
                    else:
                        field.append(char)
                        i += 1

                if i < n and text[i] not in ",\n":
                    if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                        pass
                    else:
                        raise ValueError("Unexpected character after closing quote")
            else:
                while i < n and text[i] not in ",\n":
                    if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                        break
                    field.append(text[i])
                    i += 1

            row.append("".join(field))

        rows.append(row)

        if i < n:
            if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                i += 2
            elif text[i] == "\n":
                i += 1

    return rows
