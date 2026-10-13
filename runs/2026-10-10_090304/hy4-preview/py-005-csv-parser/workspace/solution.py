from __future__ import annotations


def parse_csv(text: str) -> list[list[str]]:
    n = len(text)
    if n == 0:
        return []

    records: list[list[str]] = []
    i = 0

    while i < n:
        record: list[str] = []

        while True:
            if i < n and text[i] == '"':
                field, i = _parse_quoted_field(text, i)
            else:
                field, i = _parse_unquoted_field(text, i)

            record.append(field)

            if i == n:
                break
            if text[i] == ",":
                i += 1
                continue
            if text[i] == "\n":
                i += 1
                break
            if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                i += 2
                break

            raise ValueError("unexpected text after field")

        records.append(record)

    return records


def _parse_unquoted_field(text: str, start: int) -> tuple[str, int]:
    chars: list[str] = []
    i = start
    n = len(text)

    while i < n:
        ch = text[i]

        if ch == "," or ch == "\n":
            break
        if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
            break

        chars.append(ch)
        i += 1

    return "".join(chars), i


def _parse_quoted_field(text: str, start: int) -> tuple[str, int]:
    chars: list[str] = []
    i = start + 1
    n = len(text)

    while i < n:
        ch = text[i]

        if ch == '"':
            if i + 1 < n and text[i + 1] == '"':
                chars.append('"')
                i += 2
                continue

            i += 1

            if i == n:
                return "".join(chars), i

            nxt = text[i]
            if nxt == "," or nxt == "\n":
                return "".join(chars), i
            if nxt == "\r" and i + 1 < n and text[i + 1] == "\n":
                return "".join(chars), i

            raise ValueError("unexpected character after closing quote")

        if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
            chars.append("\r\n")
            i += 2
            continue

        chars.append(ch)
        i += 1

    raise ValueError("unterminated quoted field")
