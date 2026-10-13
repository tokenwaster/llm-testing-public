def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    i = 0

    def is_line_break(pos: int) -> bool:
        if pos >= n:
            return False
        if text[pos] == '\n':
            return True
        return pos + 1 < n and text[pos] == '\r' and text[pos + 1] == '\n'

    def line_break_length(pos: int) -> int:
        if pos + 1 < n and text[pos] == '\r' and text[pos + 1] == '\n':
            return 2
        return 1

    def parse_field(pos: int):
        if pos < n and text[pos] == '"':
            pos += 1
            parts = []
            closed = False

            while pos < n:
                ch = text[pos]
                if ch == '"':
                    if pos + 1 < n and text[pos + 1] == '"':
                        parts.append('"')
                        pos += 2
                    else:
                        pos += 1
                        closed = True
                        break
                else:
                    parts.append(ch)
                    pos += 1

            if not closed:
                raise ValueError("Unterminated quoted field")

            if pos < n:
                ch = text[pos]
                if ch != ',' and not is_line_break(pos):
                    raise ValueError("Invalid characters after closing quote")

            return ''.join(parts), pos

        parts = []
        while pos < n:
            if text[pos] == ',':
                break
            if is_line_break(pos):
                break
            parts.append(text[pos])
            pos += 1

        return ''.join(parts), pos

    records = []

    while i < n:
        fields = []

        while True:
            field, i = parse_field(i)
            fields.append(field)

            if i >= n:
                records.append(fields)
                return records

            if text[i] == ',':
                i += 1
            elif is_line_break(i):
                i += line_break_length(i)
                records.append(fields)
                break
            else:
                raise ValueError("Invalid CSV")

    return records
