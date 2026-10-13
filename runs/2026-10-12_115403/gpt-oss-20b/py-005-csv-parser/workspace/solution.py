# solution.py

def parse_csv(text: str) -> list[list[str]]:
    """
    Parse a CSV string according to RFC-4180 rules without using the csv module.
    Raises ValueError on malformed input.
    """
    if text == "":
        return []

    rows: list[list[str]] = []
    field_buffer = []  # list of characters for current field
    fields_in_row: list[str] | None = None

    i = 0
    n = len(text)

    def finish_field():
        nonlocal field_buffer, fields_in_row
        if fields_in_row is not None:
            fields_in_row.append(''.join(field_buffer))
        else:
            # first field of the row (no preceding comma)
            fields_in_row = [''.join(field_buffer)]
        field_buffer = []

    def finish_row():
        nonlocal fields_in_row, field_buffer
        if fields_in_row is None:
            # empty line -> single empty field
            rows.append([""])
        else:
            # finish last field if buffer not empty or last char was comma
            if field_buffer or (field_buffer == [] and len(fields_in_row) > 0):
                # If the row ended with a comma, we need to append an empty field
                if field_buffer == [] and (i == n or text[i] in ",\r\n"):
                    fields_in_row.append('')
            rows.append(fields_in_row)
        fields_in_row = None
        field_buffer = []

    while i < n:
        ch = text[i]

        # Handle newline sequences \r\n or \n
        if ch == '\r':
            if i + 1 < n and text[i + 1] == '\n':
                # End of record
                finish_row()
                i += 2
                continue
            else:
                raise ValueError("Malformed line ending: lone CR")
        elif ch == '\n':
            finish_row()
            i += 1
            continue

        # If we are at start of a new field
        if fields_in_row is None or (i > 0 and text[i - 1] in ",\r\n"):
            # Check for quoted field
            if ch == '"':
                # Quoted field
                i += 1  # skip opening quote
                while True:
                    if i >= n:
                        raise ValueError("Unterminated quoted field")
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':  # escaped quote
                            field_buffer.append('"')
                            i += 2
                        else:  # closing quote
                            i += 1
                            break
                    else:
                        field_buffer.append(c)
                        i += 1
                # After closing quote, next char must be comma or newline/EOF
                if i < n and text[i] not in ",\r\n":
                    raise ValueError(f"Invalid character after closing quote at position {i}")
                finish_field()
                continue
            else:
                # Unquoted field starts with a non-quote
                while True:
                    if ch == ',' or ch == '\n' or ch == '\r':
                        break
                    field_buffer.append(ch)
                    i += 1
                    if i >= n:
                        break
                    ch = text[i]
                finish_field()
                continue

        # We are inside a field (after first comma in the row)
        if ch == ',':
            finish_field()
            i += 1
            continue
        else:
            # Regular character within an unquoted field
            while True:
                if ch == ',' or ch == '\n' or ch == '\r':
                    break
                field_buffer.append(ch)
                i += 1
                if i >= n:
                    break
                ch = text[i]
            finish_field()
            continue

    # End of input: finalize any pending row
    if fields_in_row is not None or field_buffer:
        finish_row()

    return rows
