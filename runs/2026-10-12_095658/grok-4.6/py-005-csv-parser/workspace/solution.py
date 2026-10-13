def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    n = len(text)

    def at_record_sep(i: int) -> bool:
        if i >= n:
            return False
        if text[i] == "\n":
            return True
        return text[i] == "\r" and i + 1 < n and text[i + 1] == "\n"

    def skip_record_sep(i: int) -> int:
        if text[i] == "\r":
            i += 1
        if i < n and text[i] == "\n":
            i += 1
        return i

    rows: list[list[str]] = []
    row: list[str] = []
    i = 0

    while True:
        field_chars: list[str] = []

        if i >= n:
            row.append("")
            rows.append(row)
            break

        if text[i] == '"':
            i += 1
            closed = False
            while i < n:
                ch = text[i]
                if ch == '"':
                    i += 1
                    if i < n and text[i] == '"':
                        field_chars.append('"')
                        i += 1
                    else:
                        closed = True
                        break
                else:
                    field_chars.append(ch)
                    i += 1
            if not closed:
                raise ValueError("unclosed quoted field")
            if i < n and text[i] != "," and not at_record_sep(i):
                raise ValueError("unexpected data after quoted field")
        else:
            while i < n and text[i] != "," and not at_record_sep(i):
                field_chars.append(text[i])
                i += 1

        row.append("".join(field_chars))

        if i >= n:
            rows.append(row)
            break

        if text[i] == ",":
            i += 1
            continue

        i = skip_record_sep(i)
        rows.append(row)
        row = []
        if i >= n:
            break

    return rows
