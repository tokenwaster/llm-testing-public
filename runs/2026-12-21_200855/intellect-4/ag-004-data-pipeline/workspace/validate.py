import json, re

data = json.load(open("output.json"))
assert isinstance(data, list)
for r in data:
    assert set(r.keys()) == {"email", "signup", "score"}, r.keys()
    assert isinstance(r["email"], str) and "@" in r["email"] and r["email"] == r["email"].lower()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["signup"])
    assert isinstance(r["score"], int)
emails = [r["email"] for r in data]
assert emails == sorted(emails)
assert len(emails) == len(set(emails))
print("VALID:", len(data), "records")
print([r["email"] for r in data])
