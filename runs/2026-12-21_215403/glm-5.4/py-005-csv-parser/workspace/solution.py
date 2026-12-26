"""An RFC 4180-style CSV parser implemented from scratch (no `csv` module)."""

from __future__ import annotations


def parse_csv(text: str) -> list[list[str]]:
    """Parse CSV text into a list of records (each a list of field strings).

    - Fields are separated by commas; records by "\\n" or "\\r\\n".
    - A field wrapped in double quotes may contain commas, newlines
      ("\\n" or "\\r\\n"), and doubled double-quotes ("" decodes to ").
    - Quotes are only special at the start of a field.
    - A trailing newline does not create an extra record; an empty line
      is a record containing a single empty field.
    - parse_csv("") returns [].
    - Raises ValueError on malformed input (unterminated quote, or a
      character other than comma/newline/EOF after a closing quote).
    """
    if text == "":
        return []

    # Parser states.
    START = 0        # at the beginning of a field
    UNQUOTED = 1     # inside an unquoted field
    QUOTED = 2       # inside a quoted field
    AFTER_QUOTE = 3  # just after the closing quote of a quoted field

    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    state = START

    def end_field() -> None:
        nonlocal record, field, state
        record.append("".join(field))
        field = []
        state = START

    def end_record() -> None:
        nonlocal record, field, state
        record.append("".join(field))
        field = []
        records.append(record)
        record = []
        state = START

    i = 0
    n = len(text)
    while i < n:
        ch = text[i]

        if state == START:
            if ch == '"':
                state = QUOTED
                i += 1
            elif ch == ",":
                end_field()  # empty field
                i += 1
            elif ch == "\n":
                end_record()  # record whose only field is empty
                i += 1
            else:
                state = UNQUOTED  # re-process ch in the UNQUOTED state

        elif state == UNQUOTED:
            if ch == ",":
                end_field()
                i += 1
            elif ch == "\n":
                end_record()
                i += 1
            elif ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                end_record()
                i += 2
            else:
                field.append(ch)  # quotes here are literal
                i += 1

        elif state == QUOTED:
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')  # "" decodes to "
                    i += 2
                else:
                    state = AFTER_QUOTE  # closing quote
                    i += 1
            else:
                field.append(ch)  # commas and newlines are literal here
                i += 1

        else:  # AFTER_QUOTE
            if ch == ",":
                end_field()
                i += 1
            elif ch == "\n":
                end_record()
                i += 1
            elif ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                end_record()
                i += 2
            else:
                raise ValueError(
                    f"Unexpected character {ch!r} after closing quote"
                )

    if state == QUOTED:
        raise ValueError("Unterminated quoted field")
    if state != START or record:
        # Finish a pending final record (covers "a", "a,", '"a"', ...).
        end_record()

    return records
