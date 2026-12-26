import json

with open("output.json", "r", encoding="utf-8") as f:
    raw = f.read()

print(raw)
data = json.loads(raw)
assert isinstance(data, list) and len(data) == 5
for item in data:
    assert set(item.keys()) == {"email", "signup", "score"}
    assert isinstance(item["email"], str)
    assert isinstance(item["signup"], str)
    assert isinstance(item["score"], int)
assert [item["email"] for item in data] == sorted(item["email"] for item in data)
print("Validation passed!")
