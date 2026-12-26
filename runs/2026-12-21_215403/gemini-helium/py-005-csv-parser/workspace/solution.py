def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of records (lists of fields)."""
    if not text:
        return []

    records: list[list[str]] = []
    n = len(text)
    i = 0

    while i < n:
        row: list[str] = []
        while True:
            if i < n and text[i] == '"':
                i += 1  # skip opening quote
                chars: list[str] = []
                closed = False
                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            chars.append('"')
                            i += 2
                        else:
                            i += 1  # skip closing quote
                            closed = True
                            break
                    else:
                        chars.append(ch)
                        i += 1
                if not closed:
                    raise ValueError("Unterminated quoted field")
                row.append("".join(chars))

                if i == n:
                    break
                if text[i] == ",":
                    i += 1
                    continue
                if text[i] == "\n":
                    i += 1
                    break
                if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    i += 2
                    break
                raise ValueError(
                    f"Unexpected character {text[i]!r} after closing quote at index {i}"
                )
            else:
                start = i
                while i < n:
                    ch = text[i]
                    if ch == "," or ch == "\n":
                        break
                    if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                        break
                    i += 1
                row.append(text[start:i])

                if i == n:
                    break
                if text[i] == ",":
                    i += 1
                    continue
                if text[i] == "\n":
                    i += 1
                    break
                # Must be \r\n
                i += 2
                break
        records.append(row)

    return records
