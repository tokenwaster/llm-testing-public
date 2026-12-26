def parse_csv(text: str) -> list[list[str]]:
    records = []
    i = 0
    n = len(text)

    while i < n:
        fields = []
        while True:
            field, i = _parse_field(text, i, n)
            fields.append(field)
            if i >= n:
                break
            c = text[i]
            if c == ',':
                i += 1
                continue
            if c == '\n':
                i += 1
            elif c == '\r':
                i += 1
                if i < n and text[i] == '\n':
                    i += 1
            else:
                raise ValueError("unexpected character after field")
            break
        records.append(fields)

    return records


def _parse_field(text, i, n):
    if i < n and text[i] == '"':
        # Quoted field: starts with a quote.
        j = i + 1
        parts = []
        while True:
            if j >= n:
                raise ValueError("unterminated quoted field")
            c = text[j]
            if c == '"':
                if j + 1 < n and text[j + 1] == '"':
                    # Doubled double-quote decodes to one '"'
                    parts.append('"')
                    j += 2
                else:
                    # Closing quote at position j.
                    k = j + 1
                    if k < n:
                        d = text[k]
                        if d not in (',', '\n', '\r'):
                            raise ValueError(
                                "characters after closing quote")
                    return ''.join(parts), k
            else:
                # Commas, newlines, CRLFs inside quotes are literal data.
                parts.append(c)
                j += 1
    else:
        # Unquoted field: quotes have no special meaning here.
        j = i
        while j < n and text[j] not in (',', '\n', '\r'):
            j += 1
        return text[i:j], j
