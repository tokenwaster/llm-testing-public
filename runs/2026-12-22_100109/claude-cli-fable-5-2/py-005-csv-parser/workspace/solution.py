def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of records (lists of fields)."""
    n = len(text)
    if n == 0:
        return []

    rows: list[list[str]] = []
    row: list[str] = []
    i = 0

    while True:
        # --- Parse one field starting at position i ---
        if i < n and text[i] == '"':
            # Quoted field
            i += 1
            buf = []
            while True:
                j = text.find('"', i)
                if j == -1:
                    raise ValueError("unterminated quoted field")
                buf.append(text[i:j])
                if j + 1 < n and text[j + 1] == '"':
                    buf.append('"')
                    i = j + 2
                else:
                    i = j + 1
                    break
            field = "".join(buf)
        else:
            # Unquoted field: runs until comma, \n, or \r\n
            start = i
            while i < n:
                c = text[i]
                if c == "," or c == "\n":
                    break
                if c == "\r" and i + 1 < n and text[i + 1] == "\n":
                    break
                i += 1
            field = text[start:i]

        row.append(field)

        # --- Parse what follows the field ---
        if i >= n:
            rows.append(row)
            break

        c = text[i]
        if c == ",":
            i += 1
            continue  # next field in the same record (possibly empty at EOF)

        if c == "\n":
            i += 1
        elif c == "\r" and i + 1 < n and text[i + 1] == "\n":
            i += 2
        else:
            raise ValueError(
                f"unexpected character {c!r} after closing quote at position {i}"
            )

        rows.append(row)
        row = []
        if i >= n:
            # Trailing newline: no extra record
            break

    return rows
