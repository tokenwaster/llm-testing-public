def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    records = []
    for idx, line in enumerate(lines):
        if idx == len(lines) - 1 and line == "":
            continue
        if line == "":
            records.append([""])
            continue
        fields = []
        i = 0
        while i < len(line):
            if line[i] == ',':
                fields.append("")
                i += 1
                continue
            if line[i] == '"':
                i += 1
                field_chars = []
                while i < len(line) and line[i] != '"':
                    if line[i] == '"' and i + 1 < len(line) and line[i + 1] == '"':
                        field_chars.append('"')
                        i += 2
                    else:
                        field_chars.append(line[i])
                        i += 1
                if i < len(line) and line[i] == '"':
                    i += 1
                fields.append(''.join(field_chars))
            else:
                start = i
                while i < len(line) and line[i] != ',':
                    i += 1
                fields.append(line[start:i])
        records.append(fields)
    return records
