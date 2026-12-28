def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    in_quotes = False
    at_field_start = True
    finalized = False

    def end_field() -> None:
        nonlocal record, field, at_field_start
        record.append(''.join(field))
        field = []
        at_field_start = True

    def end_record() -> None:
        nonlocal record, records, at_field_start
        records.append(record)
        record = []
        at_field_start = True

    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    in_quotes = False
                    i += 1
                    if i == n:
                        end_field()
                        end_record()
                        finalized = True
                        break
                    nxt = text[i]
                    if nxt == ',':
                        end_field()
                        i += 1
                    elif nxt == '\n':
                        end_field()
                        end_record()
                        i += 1
                    elif nxt == '\r':
                        if i + 1 < n and text[i + 1] == '\n':
                            end_field()
                            end_record()
                            i += 2
                        else:
                            raise ValueError("Expected comma, newline, or EOF after closing quote")
                    else:
                        raise ValueError("Expected comma, newline, or EOF after closing quote")
            else:
                field.append(c)
                i += 1
        else:
            if at_field_start:
                if c == '"':
                    in_quotes = True
                    at_field_start = False
                    i += 1
                else:
                    field.append(c)
                    at_field_start = False
                    i += 1
            else:
                if c == ',':
                    end_field()
                    i += 1
                elif c == '\n':
                    end_field()
                    end_record()
                    i += 1
                elif c == '\r':
                    if i + 1 < n and text[i + 1] == '\n':
                        end_field()
                        end_record()
                        i += 2
                    else:
                        field.append(c)
                        i += 1
                else:
                    field.append(c)
                    i += 1

    if not finalized:
        if in_quotes:
            raise ValueError("Unclosed quote")
        if record or field:
            end_field()
            end_record()

    return records
