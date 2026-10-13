from __future__ import annotations


def parse_csv(text: str) -> list[list[str]]:
    """RFC-4180-style CSV parser implemented from scratch (no csv module).

    * Fields are separated by ','; records by '\\n' or '\\r\\n'.
    * A field that starts with '"' may contain commas, newlines, and
      doubled quotes ('""' decodes to a single '"').
    * Elsewhere '"' is an ordinary character (e.g. ab"cd stays ab"cd).
    * A trailing record terminator does not create an extra record; an
      empty line yields one record containing a single empty field.
    * Malformed input (unterminated quote, or characters after a closing
      quote other than ','/'\\n'/'\\r\\n'/EOF) raises ValueError.
    """
    n = len(text)
    if n == 0:
        return []

    records: list[list[str]] = []
    fields: list[str] = []
    i = 0

    while True:
        # ---------- parse one field, starting at index i ----------
        if i < n and text[i] == '"':
            # Quoted field.
            i += 1
            buf: list[str] = []
            closed = False
            while i < n:
                c = text[i]
                if c == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        buf.append('"')  # "" decodes to one "
                        i += 2
                    else:
                        i += 1  # closing quote
                        closed = True
                        break
                else:
                    # Commas and newlines are ordinary content here.
                    buf.append(c)
                    i += 1
            if not closed:
                raise ValueError("unterminated quoted field")
            field = "".join(buf)
        else:
            # Unquoted field: quotes have no special meaning; the field
            # runs until a comma, a record separator, or end of input.
            start = i
            while i < n:
                c = text[i]
                if c == "," or c == "\n":
                    break
                if c == "\r" and i + 1 < n and text[i + 1] == "\n":
                    break
                i += 1
            field = text[start:i]

        fields.append(field)

        # ---------- what follows the field? ----------
        if i >= n:
            # End of input: finish the current record.
            records.append(fields)
            return records

        c = text[i]
        if c == ",":
            i += 1  # another field follows in the same record
            continue

        if c == "\n":
            i += 1
        elif c == "\r" and i + 1 < n and text[i + 1] == "\n":
            i += 2
        else:
            # Anything else right after a closing quote is malformed.
            raise ValueError("unexpected character after closing quote")

        records.append(fields)
        fields = []
        if i >= n:
            # Trailing newline: do not emit an extra empty record.
            return records
