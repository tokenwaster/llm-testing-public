def parse_csv(text: str) -> list[list[str]]:
    """RFC-4180-style CSV parser implemented from scratch."""
    if text == "":
        return []

    records: list[list[str]] = []
    fields: list[str] = []
    current: list[str] = []

    in_quotes = False
    last_was_separator = False

    i = 0
    n = len(text)
    while i < n:
        if in_quotes:
            if text[i] == '"':
                if i + 1 < n and text[i + 1] == '"':
                    current.append('"')
                    i += 2
                else:
                    in_quotes = False
                    i += 1
                    if i < n and text[i] not in (',', '\n', '\r'):
                        raise ValueError(
                            "expected comma, newline, or EOF after closing quote"
                        )
            else:
                current.append(text[i])
                last_was_separator = False
                i += 1
        else:
            if text[i] == '"' and not current:
                in_quotes = True
                last_was_separator = False
                i += 1
            elif text[i] == ',':
                fields.append(''.join(current))
                current = []
                last_was_separator = False
                i += 1
            elif text[i] == '\n':
                fields.append(''.join(current))
                current = []
                records.append(fields)
                fields = []
                last_was_separator = True
                i += 1
            elif text[i] == '\r':
                fields.append(''.join(current))
                current = []
                records.append(fields)
                fields = []
                last_was_separator = True
                if i + 1 < n and text[i + 1] == '\n':
                    i += 2
                else:
                    i += 1
            else:
                current.append(text[i])
                last_was_separator = False
                i += 1

    if in_quotes:
        raise ValueError("unclosed quote")

    fields.append(''.join(current))
    if not last_was_separator:
        records.append(fields)

    return records
