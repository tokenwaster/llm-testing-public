def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []
    n = len(text)
    i = 0
    rows: list[list[str]] = []

    while True:
        if i >= n:
            break
        row: list[str] = []
        while True:
            if i >= n:
                # trailing comma -> trailing empty field
                row.append("")
                break
            if text[i] == '"':
                # quoted field
                i += 1  # skip opening quote
                buf: list[str] = []
                closed = False
                while i < n:
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    raise ValueError("unterminated quoted field")
                field = "".join(buf)
                if i >= n:
                    row.append(field)
                    break
                c = text[i]
                if c == ",":
                    row.append(field)
                    i += 1
                    continue
                elif c == "\n":
                    row.append(field)
                    i += 1
                    break
                elif c == "\r":
                    if i + 1 < n and text[i + 1] == "\n":
                        row.append(field)
                        i += 2
                        break
                    else:
                        raise ValueError("invalid character after closing quote")
                else:
                    raise ValueError("invalid character after closing quote")
            else:
                # unquoted field
                buf2: list[str] = []
                while i < n:
                    c = text[i]
                    if c == "," or c == "\n":
                        break
                    elif c == "\r":
                        if i + 1 < n and text[i + 1] == "\n":
                            break
                        else:
                            buf2.append(c)
                            i += 1
                    else:
                        buf2.append(c)
                        i += 1
                field = "".join(buf2)
                if i >= n:
                    row.append(field)
                    break
                c = text[i]
                if c == ",":
                    row.append(field)
                    i += 1
                    continue
                elif c == "\n":
                    row.append(field)
                    i += 1
                    break
                elif c == "\r":
                    # must be \r\n because loop breaks only then
                    row.append(field)
                    i += 2
                    break
        rows.append(row)
    return rows
