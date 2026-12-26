def parse_csv(text: str) -> list[list[str]]:
    records = []
    row = []
    i = 0
    end = len(text)

    if end == 0:
        return records

    while True:
        if i < end and text[i] == '"':
            i += 1
            parts = []
            while True:
                quote = text.find('"', i)
                if quote == -1:
                    raise ValueError("Unclosed quoted field")
                parts.append(text[i:quote])
                i = quote + 1
                if i == end or text[i] != '"':
                    break
                parts.append('"')
                i += 1
            row.append("".join(parts))
        else:
            start = i
            while i < end and text[i] not in ",\n" and not text.startswith("\r\n", i):
                i += 1
            row.append(text[start:i])

        if i == end:
            records.append(row)
            return records
        if text[i] == ",":
            i += 1
            continue
        if text[i] == "\n":
            i += 1
        elif text.startswith("\r\n", i):
            i += 2
        else:
            raise ValueError("Unexpected character after closing quote")

        records.append(row)
        if i == end:
            return records
        row = []
