def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of records."""
    records: list[list[str]] = []
    row: list[str] = []
    n = len(text)
    i = 0

    while i < n or row:
        # At the start of a field. If row is non-empty, a comma preceded us,
        # so a field exists here even at end of input.
        if i < n and text[i] == '"':
            i += 1
            parts: list[str] = []
            while True:
                j = text.find('"', i)
                if j == -1:
                    raise ValueError("unterminated quoted field")
                parts.append(text[i:j])
                if j + 1 < n and text[j + 1] == '"':
                    parts.append('"')
                    i = j + 2
                else:
                    i = j + 1
                    break
            row.append("".join(parts))
            if not (
                i >= n
                or text[i] == ","
                or text[i] == "\n"
                or text.startswith("\r\n", i)
            ):
                raise ValueError(
                    f"unexpected character after closing quote at index {i}"
                )
        else:
            start = i
            while i < n:
                c = text[i]
                if c == "," or c == "\n":
                    break
                if c == "\r" and i + 1 < n and text[i + 1] == "\n":
                    break
                i += 1
            row.append(text[start:i])

        # At a delimiter or end of input.
        if i < n and text[i] == ",":
            i += 1
            continue

        records.append(row)
        row = []
        if i < n:
            i += 2 if text[i] == "\r" else 1

    return records
