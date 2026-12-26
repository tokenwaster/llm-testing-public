def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of records (lists of strings)."""
    n = len(text)
    if n == 0:
        return []

    rows: list[list[str]] = []
    row: list[str] = []
    i = 0

    while True:
        # ---- parse one field starting at position i ----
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
                    # Escaped quote
                    buf.append('"')
                    i = j + 2
                else:
                    # Closing quote
                    i = j + 1
                    break
            field = "".join(buf)
            if i < n:
                c = text[i]
                if not (c == "," or c == "\n" or text.startswith("\r\n", i)):
                    raise ValueError(
                        "unexpected character after closing quote at index %d" % i
                    )
        else:
            # Unquoted field: read until comma, newline, or EOF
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

        # ---- handle the delimiter following the field ----
        if i >= n:
            rows.append(row)
            break

        c = text[i]
        if c == ",":
            i += 1
            continue  # another field follows (possibly empty at EOF)

        # Record terminator: "\n" or "\r\n"
        i += 1 if c == "\n" else 2
        rows.append(row)
        row = []
        if i >= n:
            # Trailing newline at end of input: no extra record
            break

    return rows
