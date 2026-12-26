def parse_csv(text: str) -> list[list[str]]:
    """Parse an RFC-4180-style CSV string into a list of records.

    Each record is a list of field strings. Implemented from scratch as a
    small state machine; no parsing libraries are used.
    """
    rows: list[list[str]] = []
    row: list[str] = []
    field: list[str] = []

    START, UNQUOTED, QUOTED, AFTER_QUOTE = "start", "unquoted", "quoted", "after"
    state = START

    # True when a record has been started but not yet emitted. This lets a
    # trailing newline at end-of-input avoid producing a final empty record.
    pending = False

    i = 0
    n = len(text)

    def end_field() -> None:
        nonlocal field
        row.append("".join(field))
        field = []

    def end_record() -> None:
        nonlocal row
        end_field()
        rows.append(row)
        row = []

    while i < n:
        c = text[i]

        if state == QUOTED:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')  # doubled quote -> literal quote
                    i += 2
                else:
                    state = AFTER_QUOTE
                    i += 1
            else:
                # Commas and newlines are literal inside quotes.
                field.append(c)
                i += 1
            continue

        if state == AFTER_QUOTE:
            if c == ",":
                end_field()
                state = START
                pending = True
                i += 1
            elif c == "\n":
                end_record()
                state = START
                pending = False
                i += 1
            elif c == "\r" and i + 1 < n and text[i + 1] == "\n":
                end_record()
                state = START
                pending = False
                i += 2
            else:
                raise ValueError(
                    f"unexpected character {c!r} after closing quote at index {i}"
                )
            continue

        if state == START:
            if c == '"':
                state = QUOTED
                pending = True
                i += 1
            elif c == ",":
                end_field()
                pending = True
                i += 1
            elif c == "\n":
                end_record()
                pending = False
                i += 1
            elif c == "\r" and i + 1 < n and text[i + 1] == "\n":
                end_record()
                pending = False
                i += 2
            else:
                state = UNQUOTED
                pending = True
                field.append(c)
                i += 1
            continue

        # UNQUOTED: quotes here are ordinary characters.
        if c == ",":
            end_field()
            state = START
            i += 1
        elif c == "\n":
            end_record()
            state = START
            pending = False
            i += 1
        elif c == "\r" and i + 1 < n and text[i + 1] == "\n":
            end_record()
            state = START
            pending = False
            i += 2
        else:
            field.append(c)
            i += 1

    if state == QUOTED:
        raise ValueError("unterminated quoted field")
    if pending:
        end_record()
    return rows
