def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    result: list[list[str]] = []
    i = 0
    n = len(text)

    while i < n:
        row: list[str] = []

        while True:
            # Trailing comma at EOF produces a final empty field.
            if i >= n:
                row.append("")
                result.append(row)
                return result

            if text[i] == '"':
                # Quoted field.
                i += 1  # skip opening quote
                chars: list[str] = []
                closed = False

                while i < n:
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            chars.append('"')
                            i += 2
                        else:
                            i += 1  # closing quote
                            closed = True
                            break
                    else:
                        chars.append(ch)
                        i += 1

                if not closed:
                    raise ValueError("Unterminated quoted field")

                if i >= n:
                    row.append("".join(chars))
                    result.append(row)
                    return result
                if text[i] == ",":
                    row.append("".join(chars))
                    i += 1
                    continue
                if text[i] == "\n":
                    row.append("".join(chars))
                    i += 1
                    result.append(row)
                    break
                if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    row.append("".join(chars))
                    i += 2
                    result.append(row)
                    break
                raise ValueError(
                    "Unexpected character after closing quote"
                )
            else:
                # Unquoted field: quotes are literal here.
                chars = []
                while i < n:
                    ch = text[i]
                    if ch == "," or ch == "\n":
                        break
                    if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                        break
                    chars.append(ch)
                    i += 1

                if i >= n:
                    row.append("".join(chars))
                    result.append(row)
                    return result
                if text[i] == ",":
                    row.append("".join(chars))
                    i += 1
                    continue
                if text[i] == "\n":
                    row.append("".join(chars))
                    i += 1
                    result.append(row)
                    break
                if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
                    row.append("".join(chars))
                    i += 2
                    result.append(row)
                    break
                # Unreachable: the loop above only stops at a delimiter.
                raise ValueError("Unexpected character")

    return result
