def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    results = []
    current_record = []
    i = 0
    n = len(text)

    while i < n:
        # Case 1: Quoted field
        if text[i] == '"':
            i += 1
            field_buffer = []
            while i < n:
                if text[i] == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        field_buffer.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    field_buffer.append(text[i])
                    i += 1
            current_record.append("".join(field_buffer))

            if i < n:
                if text[i] == ',':
                    i += 1
                    if i == n:
                        current_record.append("")
                elif text[i] == '\r':
                    i += 1
                    if i < n and text[i] == '\n':
                        i += 1
                    results.append(current_record)
                    current_record = []
                elif text[i] == '\n':
                    i += 1
                    results.append(current_record)
                    current_record = []
                else:
                    raise ValueError("Malformed input")
        else:
            # Case 2: Unquoted field
            field_buffer = []
            while i < n and text[i] not in (',', '\n', '\r'):
                field_buffer.append(text[i])
                i += 1
            current_record.append("".join(field_buffer))

            if i < n:
                if text[i] == ',':
                    i += 1
                    if i == n:
                        current_record.append("")
                elif text[i] == '\r':
                    i += 1
                    if i < n and text[i] == '\n':
                        i += 1
                    results.append(current_record)
                    current_record = []
                elif text[i] == '\n':
                    i += 1
                    results.append(current_record)
                    current_record = []
                else:
                    raise ValueError("Malformed input")
                    
    # The only way current_record is not added is if the last field was 
    # followed by a newline or if the loop ended.
    # If a field was followed by a newline, it was added inside the loop.
    # If a field was followed by a comma, the next iteration would have 
    # processed the empty field, or we added it if i == n.
    # If a field was at the very end, it was added to current_record 
    # and would be added at the end.
    
    if current_record:
        results.append(current_record)
        
    return results
