import json
import re

with open("output.json") as f:
    data = json.load(f)

assert isinstance(data, list), "must be a list"
for rec in data:
    assert isinstance(rec, dict)
    assert set(rec.keys()) == {"email", "signup", "score"}, f"bad keys: {rec.keys()}"
    assert isinstance(rec["email"], str)
    assert isinstance(rec["signup"], str)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec["signup"])
    assert isinstance(rec["score"], int) and not isinstance(rec["score"], bool)
    assert "@" in rec["email"] and rec["email"] == rec["email"].lower()

emails = [r["email"] for r in data]
assert emails == sorted(emails), "not sorted"
assert len(emails) == len(set(emails)), "duplicate emails"
print("All checks passed. Records:", len(data))
