def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    records = []
    i = 0
    n = len(text)

    while i < n:
        record = []
        while True:
            if i < n and text[i] == '"':
                # Quoted field
                i += 1  # skip opening quote
                field = []
                while i < n:
                    if text[i] == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            field.append('"')
                            i += 2
                        else:
                            # Closing quote
                            i += 1
                            break
                    else:
                        field.append(text[i])
                        i += 1
                else:
                    # Reached EOF without finding closing quote
                    raise ValueError("Unclosed quoted field")

                # After closing quote, expect comma, \r\n, \n, or EOF
                if i < n and text[i] == ',':
                    record.append(''.join(field))
                    i += 1
                    continue
                elif i < n and text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                    record.append(''.join(field))
                    i += 2
                    break
                elif i < n and text[i] == '\n':
                    record.append(''.join(field))
                    i += 1
                    break
                elif i == n:
                    record.append(''.join(field))
                    break
                else:
                    raise ValueError(
                        "Unexpected character after closing quote"
                    )
            else:
                # Unquoted field
                field = []
                while i < n:
                    if text[i] == ',':
                        break
                    elif text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                        break
                    elif text[i] == '\n':
                        break
                    else:
                        field.append(text[i])
                        i += 1

                record.append(''.join(field))

                if i < n and text[i] == ',':
                    i += 1
                    continue
                elif i < n and text[i] == '\r' and i + 1 < n and text[i + 1] == '\n':
                    i += 2
                    break
                elif i < n and text[i] == '\n':
                    i += 1
                    break
                elif i == n:
                    break
                else:
                    raise ValueError("Unexpected state in unquoted field")

        records.append(record)

    return records
