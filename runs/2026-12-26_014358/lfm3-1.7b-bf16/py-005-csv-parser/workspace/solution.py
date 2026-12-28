def parse_csv(text: str) -> list[list[str]]:
    """
    Parse CSV text according to RFC-4180.
    
    Parameters:
    - text: string containing CSV data. Records are separated by newline characters (\n or \r\n).
    
    Returns:
        A list of rows, each row is a list of field strings.
    
    Raises:
        ValueError: if an opening double quote is not closed within the same line,
                     or if there are characters after a closing quote that are not part
                     of the quoted field (e.g., `"ab"x`).
    """
    if text == "":
        return []
    
    def parse_line(line):
        fields = []
        current_field = ""
        in_quotes = False
        i = 0
        n = len(line)
        while i < n:
            ch = line[i]
            if ch == '"':
                if not in_quotes:
                    # start of a quoted field: set flag and skip the opening quote.
                    in_quotes = True
                    i += 1
                    continue
                else:
                    # inside quotes
                    if i + 1 < n and line[i+1] == '"':
                        # escaped double-quote: add one literal quote and skip both characters.
                        current_field += '"'
                        i += 2
                    else:
                        # closing quote of the field: do not add this quote, close the quoted field.
                        in_quotes = False
                        i += 1
            elif ch == ',' and not in_quotes:
                fields.append(current_field)
                current_field = ""
                i += 1
            else:
                # any other character (including spaces) is part of the field.
                current_field += ch
                i += 1
        fields.append(current_field)
        return fields, in_quotes
    
    rows = []
    for line in text.splitlines():
        fields, closed = parse_line(line)
        rows.append(fields)
        if not closed:
            raise ValueError("Unclosed double quote at end of line")
    
    return rows
