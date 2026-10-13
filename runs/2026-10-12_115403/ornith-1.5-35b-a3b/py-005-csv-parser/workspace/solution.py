def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of rows (list of fields)."""
    if text == "":
        return []

    n = len(text)
    records: list[list[str]] = []
    i = 0

    while i < n:
        record: list[str] = []

        while True:
            # ---- parse a single field starting at index i ----
            if i < n and text[i] == '"':
                # Quoted field
                i += 1
                buf: list[str] = []
                while True:
                    if i >= n:
                        raise ValueError("unterminated quoted field")
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1  # consume closing quote
                            break
                    else:
                        buf.append(ch)
                        i += 1
                record.append("".join(buf))
            else:
                # Unquoted (possibly empty) field
                buf: list[str] = []
                while i < n:
                    ch = text[i]
                    if ch == ',' or ch == '\n' or ch == '\r':
                        break
                    buf.append(ch)
                    i += 1
                record.append("".join(buf))

            # ---- decide what follows the field ----
            if i >= n:
                break  # EOF ends this record
            ch = text[i]
            if ch == ',':
                i += 1
                continue
            if ch == '\n':
                i += 1
                break
            if ch == '\r':
                if i + 1 < n and text[i + 1] == '\n':
                    i += 2
                else:
                    i += 1
                break
            raise ValueError("unexpected character after field")

        records.append(record)

    return records
