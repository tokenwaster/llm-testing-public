import json

with open("output.json") as f:
    d = json.load(f)

# Each object has exactly the required keys
assert all(set(r.keys()) == {"email", "signup", "score"} for r in d)
# score is an integer
assert all(isinstance(r["score"], int) for r in d)
# signup is YYYY-MM-DD
import re
assert all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["signup"]) for r in d)
# emails lowercase
assert all(r["email"] == r["email"].lower() for r in d)
# sorted by email ascending
assert d == sorted(d, key=lambda r: r["email"])
print("All checks passed:", len(d), "records")
