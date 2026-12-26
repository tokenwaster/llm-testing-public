def parse_csv(text: str) -> list[list[str]]:
    if text == "":
        return []
    result = []
    for line in text.splitlines():
        if line == "":
            result.append([""])
        else:
            result.append(line.split(","))
    return result
