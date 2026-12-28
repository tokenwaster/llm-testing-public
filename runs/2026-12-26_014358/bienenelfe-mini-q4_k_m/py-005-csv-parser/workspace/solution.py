def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []
    text = text.replace("\r\n", "\n")
    records = []
    for line in text.split("\n"):
        if line == "":
            # An empty line in the middle is one record containing a single empty field.
            records.append([""])
            continue
        fields = line.split(",")
        record_fields = []
        for field in fields:
            if field == "":
                record_fields.append("")
                continue
            if field.startswith('"') and not field.endswith('"'):
                raise ValueError("Malformed CSV")
            if field.startswith('"') and field.endswith('"'):
                inner = field[1:-1]
                inner = inner.replace('""', '"')
                record_fields.append(inner)
            else:
                record_fields.append(field)
        records.append(record_fields)
    if records and records[-1] == [""]:
        records.pop()
    return records
