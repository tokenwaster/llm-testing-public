def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text into a list of records."""
    records: list[list[str]] = []
    n = len(text)
    i = 0

    while i < n:
        record: list[str] = []

        while True:
            # Parse one field starting at position i.
            if i < n and text[i] == '"':
                i += 1
                parts: list[str] = []
                while True:
                    end = text.find('"', i)
                    if end == -1:
                        raise ValueError("unterminated quoted field")
                    parts.append(text[i:end])
                    i = end + 1
                    if i < n and text[i] == '"':
                        parts.append('"')
                        i += 1
                    else:
                        break
                record.append("".join(parts))
                if not (
                    i >= n
                    or text[i] in ",\n"
                    or text.startswith("\r\n", i)
                ):
                    raise ValueError(
                        f"unexpected character after closing quote at index {i}"
                    )
            else:
                start = i
                while (
                    i < n
                    and text[i] not in ",\n"
                    and not text.startswith("\r\n", i)
                ):
                    i += 1
                record.append(text[start:i])

            # Now at a comma, a newline, or the end of the input.
            if i < n and text[i] == ",":
                i += 1
                continue
            if i < n:
                i += 2 if text[i] == "\r" else 1
            break

        records.append(record)

    return records
