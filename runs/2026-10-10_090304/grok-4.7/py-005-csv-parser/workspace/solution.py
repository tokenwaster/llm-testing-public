def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    records: list[list[str]] = []
    record: list[str] = []
    i = 0
    n = len(text)

    def eol_len(idx: int) -> int:
        if text[idx] == "\n":
            return 1
        if text[idx] == "\r" and idx + 1 < n and text[idx + 1] == "\n":
            return 2
        return 0

    while i < n:
        if text[i] == '"':
            i += 1
            chars: list[str] = []
            closed = False
            while i < n:
                if text[i] == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    chars.append(text[i])
                    i += 1
            if not closed:
                raise ValueError("unterminated quoted field")
            record.append("".join(chars))
            if i >= n:
                break
            el = eol_len(i)
            if el:
                records.append(record)
                record = []
                i += el
                continue
            if text[i] == ",":
                i += 1
                if i >= n:
                    record.append("")
                    break
                continue
            raise ValueError("unexpected character after quoted field")
        else:
            chars = []
            while i < n:
                el = eol_len(i)
                if el:
                    record.append("".join(chars))
                    records.append(record)
                    record = []
                    i += el
                    break
                if text[i] == ",":
                    record.append("".join(chars))
                    i += 1
                    if i >= n:
                        record.append("")
                    break
                chars.append(text[i])
                i += 1
            else:
                record.append("".join(chars))

    if record:
        records.append(record)
    return records
