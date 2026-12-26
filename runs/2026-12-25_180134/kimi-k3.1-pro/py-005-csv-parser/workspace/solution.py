def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text without using a parsing library."""
    if text == "":
        return []

    records: list[list[str]] = []
    record: list[str] = []
    i = 0
    length = len(text)

    while i < length:
        if text[i] == '"':
            # Parse a quoted field.
            i += 1
            parts: list[str] = []

            while True:
                if i >= length:
                    raise ValueError("unterminated quoted field")

                char = text[i]
                if char == '"':
                    if i + 1 < length and text[i + 1] == '"':
                        parts.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    parts.append(char)
                    i += 1

            field = "".join(parts)

            if i < length:
                char = text[i]
                is_crlf = (
                    char == "\r"
                    and i + 1 < length
                    and text[i + 1] == "\n"
                )
                if char != "," and char != "\n" and not is_crlf:
                    raise ValueError(
                        "unexpected character after closing quote"
                    )
        else:
            # Parse an unquoted field; quotes here have no special meaning.
            start = i
            while i < length:
                char = text[i]
                if char == "," or char == "\n":
                    break
                if (
                    char == "\r"
                    and i + 1 < length
                    and text[i + 1] == "\n"
                ):
                    break
                i += 1
            field = text[start:i]

        record.append(field)

        if i == length:
            records.append(record)
            break

        if text[i] == ",":
            i += 1
            if i == length:
                # A trailing comma starts one final empty field.
                record.append("")
                records.append(record)
                break
            continue

        # Consume a record separator.
        if text[i] == "\r":
            i += 2
        else:
            i += 1

        records.append(record)
        record = []

        if i == length:
            # A trailing newline does not create another record.
            break

    return records
