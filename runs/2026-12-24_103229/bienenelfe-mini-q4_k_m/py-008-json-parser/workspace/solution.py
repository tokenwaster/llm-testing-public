def parse(text: str):
    import json
    try:
        return json.loads(text)
    except Exception:
        return None
