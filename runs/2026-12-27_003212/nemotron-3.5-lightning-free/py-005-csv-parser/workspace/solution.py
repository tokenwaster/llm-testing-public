def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    if n == 0:
        return []

    i = 0
    result = []
    current_record = []
    current_field = []
    in_quote = False
    just_closed_quote = False

    while i < n:
        c = text[i]
        if in_quote:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    # escaped double-quote
                    current_field.append('"')
                    i += 2
                else:
                    # closing quote – finalize the field
                    field_str = ''.join(current_field)
                    current_record.append(field_str)
                    current_field = []
                    in_quote = False
                    just_closed_quote = True
                    i += 1
            else:
                current_field.append(c)
                i += 1
        else:
            if c == '"':
                # start of a quoted field
                in_quote = True
                just_closed_quote = False
                current_field = []
                i += 1
            elif c == ',':
                # comma separates fields
                if not just_closed_quote:
                    field_str = ''.join(current_field)
                    current_record.append(field_str)
                    current_field = []
                just_closed_quote = False
                i += 1
            elif c == '\n' or c == '\r':
                # newline / carriage return ends the current record
                if not just_closed_quote:
                    field_str = ''.join(current_field)
                    current_record.append(field_str)
                    current_field = []
                    just_closed_quote = False

                # determine how many characters the newline consumes
                if c == '\n':
                    consumed = 1
                elif c == '\r' and i + 1 < n and text[i + 1] == '\n':
                    consumed = 2
                else:  # lone \r (should not appear in well‑formed input, but treat as newline)
                    consumed = 1

                is_trailing = (i + consumed == n)

                if is_trailing:
                    # A trailing newline at the very end does not create an extra record.
                    # We only add the current record if there was actual content before this newline.
                    if len(text[:i]) > 0:
                        result.append(current_record)
                    # reset for the next (non‑existent) record
                    current_record = []
                    current_field = []
                    # i will become n, loop ends
                else:
                    # not trailing – finalize the record and start a new one
                    result.append(current_record)
                    current_record = []
                    current_field = []
                    i += consumed
            else:
                # regular character – part of an unquoted field
                current_field.append(c)
                i += 1

    # After the loop, if there is any remaining record/field (input without trailing newline),
    # add it to the result.  We must not add an extra record if the input ended with a trailing newline
    # that was already handled inside the loop.
    if not (text.endswith('\n') or text.endswith('\r\n')):
        # finalize last field if needed
        if not just_closed_quote:
            field_str = ''.join(current_field)
            current_record.append(field_str)
            current_field = []
        result.append(current_record)

    return result
