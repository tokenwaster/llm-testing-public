def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text without using any parsing library.

    - Fields separated by ',', records by '\\n' or '\\r\\n'.
    - A field that *starts* with '"' is quoted: it may contain commas,
      newlines and doubled quotes ('""' -> '"').
    - Quotes elsewhere are literal characters.
    - A trailing newline does not create an extra record; an empty line
      in the middle is a record with one empty field.
    - Unclosed quotes, or junk after a closing quote, raise ValueError.
    """
    if text == "":
        return []

    n = len(text)
    records: list[list[str]] = []
    row: list[str] = []
    i = 0

    def is_record_end(pos: int) -> bool:
        if pos >= n:
            return False
        ch = text[pos]
        if ch == "\n":
            return True
        if ch == "\r" and pos + 1 < n and text[pos + 1] == "\n":
            return True
        return False

    while i < n:
        chars: list[str] = []

        if text[i] == '"':
            # Quoted field.
            i += 1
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
                raise ValueError("unterminated quoted field")
            # Only ',', a record separator, or EOF may follow the closing quote.
            if i < n and text[i] != "," and not is_record_end(i):
                raise ValueError(
                    "unexpected character after closing quote at position %d" % i
                )
        else:
            # Unquoted field: quotes are literal here.
            while i < n and text[i] != "," and not is_record_end(i):
                chars.append(text[i])
                i += 1

        row.append("".join(chars))

        if i >= n:
            records.append(row)
            break

        if text[i] == ",":
            i += 1
            if i >= n:
                # Trailing comma means a final empty field.
                row.append("")
                records.append(row)
                break
            continue

        # Record separator.
        if text[i] == "\r":
            i += 2
        else:
            i += 1
        records.append(row)
        row = []
        if i >= n:
            # Trailing newline: no extra empty record.
            break

    return records
