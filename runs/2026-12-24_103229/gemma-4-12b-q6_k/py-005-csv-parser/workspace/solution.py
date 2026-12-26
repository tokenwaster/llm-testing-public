def parse_csv(text: str) -> list[list[str]]:
    """
    Parses a CSV string into a list of lists of strings based on RFC-4180 rules.
    """
    if not text:
        return []

    results = []
    current_record = []
    current_field = []
    in_quotes = False
    i = 0
    n = len(text)

    while i < n:
        char = text[i]

        if not in_quotes:
            if char == '"':
                # Quotes only have special meaning if the field starts with a quote
                if not current_field:
                    in_quotes = True
                else:
                    current_field.append(char)
            elif char == ',':
                current_record.append("".join(current_field))
                current_field = []
            elif char == '\n' or char == '\r':
                # Record separator
                current_record.append("".join(current_field))
                results.append(current_record)
                current_record = []
                current_field = []
                # Handle CRLF
                if char == '\r' and i + 1 < n and text[i+1] == '\n':
                    i += 1
            else:
                current_field.append(char)
        else:
            # Inside a quoted field
            if char == '"':
                # Check for doubled double-quotes
                if i + 1 < n and text[i+1] == '"':
                    current_field.append('"')
                    i += 1
                else:
                    in_quotes = False
                    # Check for characters after closing quote
                    if i + 1 < n:
                        next_char = text[i+1]
                        if next_char not in (',', '\n', '\r'):
                            raise ValueError("Malformed input: characters after closing quote")
            else:
                current_field.append(char)
        i += 1

    if in_quotes:
        raise ValueError("Malformed input: unclosed quote")

    # Handle the remaining content after the last loop iteration.
    # If the text did not end with a newline (or CRLF), we need to add
    # the current record (which contains the final field).
    if n > 0 and text[n-1] not in ('\n', '\r'):
        current_record.append("".join(current_field))
        results.append(current_record)

    return results
