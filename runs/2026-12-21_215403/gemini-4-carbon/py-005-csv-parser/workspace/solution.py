def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of records (lists of fields)."""
    if not text:
        return []

    records: list[list[str]] = []
    n = len(text)
    i = 0

    while i < n:
        record: list[str] = []
        while True:
            if i < n and text[i] == '"':
                # Quoted field
                i += 1
                chars: list[str] = []
                closed = False
                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            chars.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        chars.append(ch)
                        i += 1

                if not closed:
                    raise ValueError("Unclosed quote in CSV input")

                record.append("".join(chars))

                if i == n:
                    records.append(record)
                    break
                if text[i] == ",":
                    i += 1
                elif text[i] == "\n":
                    i += 1
                    records.append(record)
                    break
                elif text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    i += 2
                    records.append(record)
                    break
                else:
                    raise ValueError(
                        f"Unexpected character {text[i]!r} after closing quote"
                    )
            else:
                # Unquoted field
                start = i
                while i < n:
                    ch = text[i]
                    if ch == "," or ch == "\n":
                        break
                    if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                        break
                    i += 1

                record.append(text[start:i])

                if i == n:
                    records.append(record)
                    break
                if text[i] == ",":
                    i += 1
                elif text[i] == "\n":
                    i += 1
                    records.append(record)
                    break
                elif text[i] == "\r":  # Followed by '\n'
                    i += 2
                    records.append(record)
                    break

    return records
