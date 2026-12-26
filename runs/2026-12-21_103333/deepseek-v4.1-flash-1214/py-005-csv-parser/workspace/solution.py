def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    records = []
    row = []
    i = 0
    n = len(text)

    while True:
        if i < n and text[i] == '"':
            i += 1
            chars = []
            while i < n:
                ch = text[i]
                if ch == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    chars.append(ch)
                    i += 1
            else:
                raise ValueError("unterminated quoted field")

            if i < n:
                if text[i] == "," or text[i] == "\n":
                    pass
                elif text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    pass
                else:
                    raise ValueError("invalid character after closing quote")

            row.append("".join(chars))
        else:
            chars = []
            while i < n:
                ch = text[i]
                if ch == "," or ch == "\n":
                    break
                if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                    break
                chars.append(ch)
                i += 1
            row.append("".join(chars))

        if i >= n:
            records.append(row)
            break

        if text[i] == ",":
            i += 1
            continue

        if text[i] == "\n":
            records.append(row)
            row = []
            i += 1
            if i >= n:
                break
            continue

        if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
            records.append(row)
            row = []
            i += 2
            if i >= n:
                break
            continue

    return records
