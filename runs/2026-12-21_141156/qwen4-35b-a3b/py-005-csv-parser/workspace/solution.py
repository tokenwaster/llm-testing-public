"""A small, dependency-free RFC-4180-style CSV parser.

Only the Python standard library (in fact, nothing) is used: the parser is a
hand written character scanner.
"""

__all__ = ["parse_csv"]


def parse_csv(text: str) -> list[list[str]]:
    """Parse ``text`` and return a list of records, each a list of fields.

    Rules implemented:
      * fields are separated by ``,``
      * records are separated by ``\\n`` or ``\\r\\n``
      * a field starting with ``"`` is quoted and may contain ``,`` , newlines
        and ``""`` (which decodes to a single ``"``)
      * quotes are only special at the very start of a field
      * a trailing newline does not produce an extra record, but a blank line
        in the middle yields a record with one empty field
      * ``parse_csv("")`` returns ``[]``
      * an unterminated quoted field, or junk after a closing quote, raises
        ``ValueError``
    """
    if text == "":
        return []

    n = len(text)
    i = 0
    records: list[list[str]] = []

    # Each iteration of this loop consumes exactly one record.
    while i < n:
        record: list[str] = []

        # Inner loop: the fields of the current record.
        while True:
            if i >= n:
                # Reached EOF right after a comma, e.g. 'a,' -> ['a', '']
                record.append("")
                break

            if text[i] == '"':
                # ---------------- quoted field ----------------
                i += 1                     # skip the opening quote
                buf: list[str] = []
                closed = False
                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')   # "" -> "
                            i += 2
                            continue
                        i += 1                # skip the closing quote
                        closed = True
                        break
                    buf.append(ch)            # commas and newlines included
                    i += 1
                if not closed:
                    raise ValueError(
                        "malformed CSV: unterminated quoted field starting at index %d"
                        % (i - 1)
                    )
                record.append("".join(buf))

                if i >= n:
                    break                     # EOF terminates the record

                ch = text[i]
                if ch == ',':
                    i += 1
                    continue                  # another field follows
                if ch == '\n':
                    i += 1
                    break                     # end of record
                if ch == '\r':
                    i += 1
                    if i < n and text[i] == '\n':
                        i += 1
                    break                     # end of record
                raise ValueError(
                    "malformed CSV: unexpected character %r after closing quote "
                    "at index %d" % (ch, i)
                )

            # ---------------- unquoted field ----------------
            start = i
            while i < n and text[i] not in ',\r\n':
                i += 1
            record.append(text[start:i])      # quotes inside are literal

            if i >= n:
                break                         # EOF terminates the record
            if text[i] == ',':
                i += 1
                continue                      # another field follows
            # '\r' or '\n'
            if text[i] == '\r':
                i += 1
                if i < n and text[i] == '\n':
                    i += 1
            else:
                i += 1
            break                             # end of record

        records.append(record)

    return records
