def parse_csv(text: str) -> list[list[str]]:
    """Parse an RFC-4180-style CSV string into a list of records."""
    records: list[list[str]] = []
    n = len(text)
    i = 0

    while i < n:
        record: list[str] = []
        while True:
            if i < n and text[i] == '"':
                i += 1  # consume opening quote
                parts: list[str] = []
                while True:
                    q = text.find('"', i)
                    if q == -1:
                        raise ValueError("Unterminated quoted field")
                    if q + 1 < n and text[q + 1] == '"':
                        parts.append(text[i : q + 1])
                        i = q + 2
                    else:
                        parts.append(text[i:q])
                        i = q + 1
                        break
                record.append("".join(parts))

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
                    f"Unexpected character {text[i]!r} after closing quote at position {i}"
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
                record.append(text[start:i])

                if i == n:
                    break
                if text[i] == ",":
                    i += 1
                    continue
                if text[i] == "\n":
                    i += 1
                    break
                # Otherwise delimiter is '\r\n'
                i += 2
                break

        records.append(record)

    return records
