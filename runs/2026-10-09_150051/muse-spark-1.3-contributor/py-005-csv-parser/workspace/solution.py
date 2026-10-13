def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []
    s = text.replace("\r\n", "\n")
    n = len(s)
    i = 0
    records: list[list[str]] = []
    while i < n:
        record: list[str] = []
        while True:
            if i < n and s[i] == '"':
                i += 1
                buf: list[str] = []
                closed = False
                while i < n:
                    ch = s[i]
                    if ch == '"':
                        if i + 1 < n and s[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(ch)
                        i += 1
                if not closed:
                    raise ValueError("unclosed quote")
                field = "".join(buf)
                if i < n:
                    ch = s[i]
                    if ch == ",":
                        record.append(field)
                        i += 1
                        if i >= n:
                            record.append("")
                            break
                        if s[i] == "\n":
                            record.append("")
                            i += 1
                            break
                    elif ch == "\n":
                        record.append(field)
                        i += 1
                        break
                    else:
                        raise ValueError("invalid character after closing quote")
                else:
                    record.append(field)
                    break
            else:
                buf = []
                while i < n and s[i] != "," and s[i] != "\n":
                    buf.append(s[i])
                    i += 1
                field = "".join(buf)
                if i < n:
                    if s[i] == ",":
                        record.append(field)
                        i += 1
                        if i >= n:
                            record.append("")
                            break
                        if s[i] == "\n":
                            record.append("")
                            i += 1
                            break
                    else:
                        record.append(field)
                        i += 1
                        break
                else:
                    record.append(field)
                    break
        records.append(record)
    return records
