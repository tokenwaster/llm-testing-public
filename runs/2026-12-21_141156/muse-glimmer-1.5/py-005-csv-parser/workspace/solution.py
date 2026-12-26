def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []

    result: list[list[str]] = []
    n = len(text)
    i = 0

    while i < n:
        record: list[str] = []

        while True:
            # Parse a single field
            if i < n and text[i] == '"':
                # Quoted field
                i += 1  # opening quote
                chars: list[str] = []
                closed = False
                while i < n:
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            chars.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        chars.append(c)
                        i += 1
                if not closed:
                    raise ValueError("Unterminated quoted field")
                record.append("".join(chars))

                # After closing quote, only comma, newline, or EOF is allowed
                if i >= n:
                    break
                elif text[i] == ",":
                    i += 1
                    continue
                elif text[i] == "\n":
                    i += 1
                    break
                elif text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    i += 2
                    break
                else:
                    raise ValueError("Unexpected character after closing quote")
            else:
                # Unquoted field (includes EOF case after a trailing comma)
                start = i
                while i < n:
                    c = text[i]
                    if c == "," or c == "\n":
                        break
                    if c == "\r" and i + 1 < n and text[i + 1] == "\n":
                        break
                    i += 1
                record.append(text[start:i])

                if i >= n:
                    break
                elif text[i] == ",":
                    i += 1
                    continue
                elif text[i] == "\n":
                    i += 1
                    break
                elif text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    i += 2
                    break
                else:
                    # Should be unreachable, as lone '\r' is treated as literal above
                    break

        result.append(record)

    return result
