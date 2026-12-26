def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    # Strip single trailing newline
    if text.endswith('\r\n'):
        text = text[:-2]
    elif text.endswith('\n'):
        text = text[:-1]

    if not text:
        return [[""]]

    records = []
    record = []
    i = 0
    n = len(text)

    while i <= n:
        if i == n:
            record.append("")
            records.append(record)
            break

        if text[i] == '"':
            # Quoted field
            i += 1
            field = []
            while True:
                if i >= n:
                    raise ValueError("unclosed quote")
                if text[i] == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        field.append('"')
                        i += 2
                    else:
                        # End of quoted field
                        i += 1
                        break
                else:
                    field.append(text[i])
                    i += 1

            # After closing quote, expect comma, newline, or EOF
            if i < n:
                if text[i] == ',':
                    i += 1
                    record.append("".join(field))
                elif text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                    record.append("".join(field))
                    records.append(record)
                    record = []
                    i += 2
                elif text[i] == '\n':
                    record.append("".join(field))
                    records.append(record)
                    record = []
                    i += 1
                else:
                    raise ValueError(f"unexpected character after closing quote: {text[i]!r}")
            else:
                record.append("".join(field))
                records.append(record)
                break
        else:
            # Unquoted field
            field = []
            while i < n and text[i] not in (',', '\n', '\r'):
                field.append(text[i])
                i += 1

            record.append("".join(field))

            if i >= n:
                records.append(record)
                break
            elif text[i] == ',':
                i += 1
                # If comma is last char before end, loop will add empty field
            elif text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                records.append(record)
                record = []
                i += 2
            elif text[i] == '\n':
                records.append(record)
                record = []
                i += 1

    return records
