#!/usr/bin/env python3
"""Verify output.json satisfies all cleaning rules."""
import json
import re

with open("output.json", encoding="utf-8") as f:
    data = json.load(f)

assert isinstance(data, list), "output must be a JSON array"

# Exact keys and types
for rec in data:
    assert set(rec.keys()) == {"email", "signup", "score"}, f"bad keys: {rec}"
    assert isinstance(rec["email"], str)
    assert isinstance(rec["signup"], str)
    assert isinstance(rec["score"], int) and not isinstance(rec["score"], bool)

# Emails lowercase, contain @
for rec in data:
    assert rec["email"] == rec["email"].lower(), f"not lowercase: {rec}"
    assert "@" in rec["email"]

# Date format YYYY-MM-DD
for rec in data:
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec["signup"]), f"bad date: {rec}"

# Sorted by email ascending
emails = [rec["email"] for rec in data]
assert emails == sorted(emails), "not sorted"

# Unique emails (deduped)
assert len(emails) == len(set(emails)), "duplicate emails remain"

# Expected content derived by hand from data.csv:
#   alice@example.com: rows 82 (2024-01-15) and 88 (2024-01-20) -> keep 88
#   bob@mail.net: 91 (15/02/2024 -> 2024-02-15) and 85 -> keep 91
#   carol@site.org: 77, 2024-03-02
#   dave-at-nowhere: no '@' -> dropped
#   erin@works.io: empty score -> dropped
#   frank@shop.co: 64, 2024-06-11
#   gina@lab.ai: 70, 07/07/2024 -> 2024-07-07
#   empty email row -> dropped
expected = [
    {"email": "alice@example.com", "signup": "2024-01-20", "score": 88},
    {"email": "bob@mail.net", "signup": "2024-02-15", "score": 91},
    {"email": "carol@site.org", "signup": "2024-03-02", "score": 77},
    {"email": "frank@shop.co", "signup": "2024-06-11", "score": 64},
    {"email": "gina@lab.ai", "signup": "2024-07-07", "score": 70},
]
assert data == expected, f"mismatch:\n{data}\nvs\n{expected}"

print("All verification checks passed.")
print(f"Records: {len(data)}")
for rec in data:
    print(rec)
