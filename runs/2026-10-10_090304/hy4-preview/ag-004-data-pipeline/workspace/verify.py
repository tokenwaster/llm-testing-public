import json, re, csv

with open("output.json", encoding="utf-8") as fh:
    data = json.load(fh)

assert isinstance(data, list), "top level must be a JSON array"

seen_emails = []
for rec in data:
    # exactly the required keys
    assert set(rec) == {"email", "signup", "score"}, f"bad keys: {set(rec)}"
    # types
    assert isinstance(rec["email"], str) and isinstance(rec["signup"], str)
    assert isinstance(rec["score"], int) and not isinstance(rec["score"], bool)
    # email normalized + valid
    assert rec["email"] == rec["email"].lower(), f"not lowercase: {rec['email']}"
    assert "@" in rec["email"] and rec["email"], f"bad email: {rec['email']}"
    # date format
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec["signup"]), rec["signup"]
    seen_emails.append(rec["email"])

# sorted ascending & unique
assert seen_emails == sorted(seen_emails), "not sorted by email"
assert len(seen_emails) == len(set(seen_emails)), "duplicate emails remain"

# cross-check against source: kept row must be the max score for that email
raw = list(csv.DictReader(open("data.csv", encoding="utf-8-sig", newline="")))
expected = {}
for r in raw:
    e, s = (r["email"] or "").strip(), (r["score"] or "").strip()
    if not e or "@" not in e or not s:
        continue
    expected[e.lower()] = max(expected.get(e.lower(), -1), int(s))
assert {r["email"]: r["score"] for r in data} == expected, "score/dedup mismatch"

print("ALL CHECKS PASSED")
print(json.dumps(data, indent=2))
