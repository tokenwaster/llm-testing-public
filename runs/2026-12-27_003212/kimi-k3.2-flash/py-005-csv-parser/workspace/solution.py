def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    rows: list[list[str]] = []
    n = len(text)
    i = 0

    while i < n:
        row: list[str] = []

        while True:
            chars: list[str] = []

            if text[i] == '"':
                i += 1
                closed = False

                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            chars.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        chars.append(ch)
                        i += 1

                if not closed:
                    raise ValueError("Unclosed quoted field")

                if i < n:
                    valid_ending = (
                        text[i] == ','
                        or text[i] == '\n'
                        or (
                            text[i] == '\r'
                            and i + 1 < n
                            and text[i + 1] == '\n'
                        )
                    )
                    if not valid_ending:
                        raise ValueError("Unexpected characters after closing quote")
            else:
                while i < n:
                    ch = text[i]
                    if ch == ',' or ch == '\n':
                        break
                    if ch == '\r' and i + 1 < n and text[i + 1] == '\n':
                        break
                    chars.append(ch)
                    i += 1

            row.append("".join(chars))

            if i == n:
                rows.append(row)
                return rows

            if text[i] == ',':
                i += 1
                if i == n:
                    row.append("")
                    rows.append(row)
                    return rows
                continue

            if text[i] == '\n':
                i += 1
            else:
                i += 2

            rows.append(row)
            break

    return rows
