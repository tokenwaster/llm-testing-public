def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    records = []
    fields = []
    buf = []
    i = 0

    in_quotes = False
    after_quote = False
    at_field_start = True
    record_started = n > 0

    def finish_field() -> None:
        nonlocal fields, buf, at_field_start, after_quote
        fields.append("".join(buf))
        buf = []
        at_field_start = True
        after_quote = False

    def finish_record() -> None:
        nonlocal fields, buf, at_field_start, in_quotes, after_quote, record_started
        records.append(fields)
        fields = []
        buf = []
        at_field_start = True
        in_quotes = False
        after_quote = False
        record_started = False

    while i < n:
        if not record_started:
            record_started = True

        if in_quotes:
            c = text[i]
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    buf.append('"')
                    i += 2
                else:
                    in_quotes = False
                    after_quote = True
                    i += 1
            elif c == '\r' and i + 1 < n and text[i + 1] == '\n':
                buf.append('\r')
                buf.append('\n')
                i += 2
            else:
                buf.append(c)
                i += 1
            continue

        if after_quote:
            c = text[i]
            if c == ',':
                finish_field()
                i += 1
                continue
            if c == '\n':
                finish_field()
                finish_record()
                i += 1
                continue
            if c == '\r' and i + 1 < n and text[i + 1] == '\n':
                finish_field()
                finish_record()
                i += 2
                continue
            raise ValueError("unexpected character after closing quote")

        c = text[i]

        if c == ',':
            finish_field()
            i += 1
            continue

        if c == '\n':
            finish_field()
            finish_record()
            i += 1
            continue

        if c == '\r' and i + 1 < n and text[i + 1] == '\n':
            finish_field()
            finish_record()
            i += 2
            continue

        if c == '"' and at_field_start:
            in_quotes = True
            at_field_start = False
            i += 1
            continue

        buf.append(c)
        at_field_start = False
        i += 1

    if in_quotes:
        raise ValueError("unclosed quoted field")

    if record_started:
        finish_field()
        finish_record()

    return records
