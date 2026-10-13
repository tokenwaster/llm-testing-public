from __future__ import annotations


def parse_csv(text: str) -> list[list[str]]:
    """Parse RFC-4180-style CSV text (from scratch, no csv module).

    Rules implemented:
      * Fields are separated by ','; records by '\\n' or '\\r\\n'.
      * A field that *starts* with a double quote is quoted: it may contain
        commas, line breaks ('\\n' or '\\r\\n') and doubled quotes ('""'
        decodes to one '"').  A quote anywhere else in a field is a literal
        character.
      * An empty field decodes to ''  (the line a,,b has three fields).
      * A trailing line terminator does not create an extra record, but an
        empty line is one record containing a single empty field.
      * parse_csv('') == [].
      * Malformed input -- an opening quote that is never closed, or
        characters after a closing quote that are not a comma / line break /
        EOF -- raises ValueError.
    """
    n = len(text)
    records: list[list[str]] = []
    pos = 0

    def terminator_length(i: int) -> int:
        """Length of the record terminator at index i: 1 for '\\n',
        2 for '\\r\\n', 0 if there is none."""
        if i >= n:
            return 0
        if text[i] == "\n":
            return 1
        if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
            return 2
        return 0

    while pos < n:  # one outer iteration == one record
        record: list[str] = []

        while True:  # one inner iteration == one field
            if pos < n and text[pos] == '"':
                # ---------------- quoted field ----------------
                pos += 1  # consume the opening quote
                chunks: list[str] = []
                closed = False
                while pos < n:
                    ch = text[pos]
                    if ch == '"':
                        if pos + 1 < n and text[pos + 1] == '"':
                            chunks.append('"')  # '""' -> '"'
                            pos += 2
                        else:
                            pos += 1  # consume the closing quote
                            closed = True
                            break
                    else:
                        chunks.append(ch)  # literal content (commas, CRLF, ...)
                        pos += 1
                if not closed:
                    raise ValueError(
                        "malformed CSV: opening quote is never closed"
                    )
                field = "".join(chunks)

                # After a closing quote only a comma, a line terminator,
                # or the end of the input may follow.
                if pos < n:
                    ch = text[pos]
                    if (
                        ch != ","
                        and ch != "\n"
                        and not (
                            ch == "\r" and pos + 1 < n and text[pos + 1] == "\n"
                        )
                    ):
                        raise ValueError(
                            "malformed CSV: unexpected characters after a "
                            "closing quote"
                        )
            else:
                # ------------- unquoted (possibly empty) field -------------
                start = pos
                while pos < n:
                    ch = text[pos]
                    if ch == "," or ch == "\n":
                        break
                    if ch == "\r" and pos + 1 < n and text[pos + 1] == "\n":
                        break
                    pos += 1
                field = text[start:pos]

            record.append(field)

            # ---------------- field / record boundary ----------------
            if pos >= n:
                break  # end of input terminates the record
            ch = text[pos]
            if ch == ",":
                pos += 1
                if pos >= n:
                    record.append("")  # trailing comma -> empty last field
                    break
                continue  # another field follows in this record
            term = terminator_length(pos)
            if term == 0:  # unreachable (guarded above); safety net
                raise ValueError("malformed CSV: unexpected character")
            pos += term
            break  # line terminator ends the record

        records.append(record)

    return records
