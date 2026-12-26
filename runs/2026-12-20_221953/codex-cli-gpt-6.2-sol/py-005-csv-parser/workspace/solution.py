def parse_csv(text: str) -> list[list[str]]:
    if not text:
        return []

    records: list[list[str]] = []
    record: list[str] = []
    index = 0
    length = len(text)

    while True:
        if index < length and text[index] == '"':
            index += 1
            characters: list[str] = []

            while index < length:
                character = text[index]
                index += 1
                if character == '"':
                    if index == length or text[index] != '"':
                        break
                    index += 1
                characters.append(character)
            else:
                raise ValueError("Unclosed quoted field")

            field = "".join(characters)
        else:
            start = index
            while index < length:
                if text[index] in ",\n" or text.startswith("\r\n", index):
                    break
                index += 1
            field = text[start:index]

        record.append(field)

        if index == length:
            records.append(record)
            return records

        if text[index] == ",":
            index += 1
            continue

        if text[index] == "\n":
            index += 1
        elif text.startswith("\r\n", index):
            index += 2
        else:
            raise ValueError("Unexpected character after closing quote")

        records.append(record)
        if index == length:
            return records
        record = []
