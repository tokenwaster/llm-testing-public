def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    records: list[list[str]] = []
    record: list[str] = []
    i = 0
    n = len(text)

    def is_newline(pos: int) -> bool:
        return pos < n and (
            text[pos] == "\n"
            or (text[pos] == "\r" and pos + 1 < n and text[pos + 1] == "\n")
        )

    while True:
        if i < n and text[i] == '"':
            i += 1
            chars: list[str] = []
            while True:
                if i == n:
                    raise ValueError("Unclosed quoted field")
                if text[i] == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    chars.append(text[i])
                    i += 1

            if i < n and text[i] != "," and not is_newline(i):
                raise ValueError("Invalid character after closing quote")
            field = "".join(chars)
        else:
            start = i
            while i < n and text[i] != "," and not is_newline(i):
                i += 1
            field = text[start:i]

        record.append(field)

        if i == n:
            records.append(record)
            return records

        if text[i] == ",":
            i += 1
            continue

        records.append(record)
        record = []
        i += 2 if text[i] == "\r" else 1
        if i == n:
            return records
