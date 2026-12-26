#!/usr/bin/env python3
"""Independent re-derivation and structural validation of output.json."""
import json
from datetime import datetime

with open("data.csv", encoding="utf-8-sig") as fh:
    lines = [l.rstrip("\n") for l in fh if l.strip()]

header, body = lines[0], lines[1:]
assert [h.strip().lower() for h in header.split(",")] == ["email", "signup", "score"], header

# --- re-derive expected result from scratch ---
valid = []
for line in body:
    parts = line.split(",")
    assert len(parts) == 3, f"unexpected column count: {line!r}"
    email, signup, score = (p.strip() for p in parts)
    if email == "" or "@" not in email or score == "":
        continue  # rule 1
    email = email.lower()  # rule 2
    if "-" in signup and len(signup) == 10 and signup[4] == "-":
        d = datetime.strptime(signup, "%Y-%m-%d")
    elif "/" in signup and len(signup) == 10:
        d = datetime.strptime(signup, "%d/%m/%Y")
    else:
        raise AssertionError(f"bad date {signup!r}")
    valid.append((email, d.strftime("%Y-%m-%d"), int(score)))

best = {}
for e, s, sc in valid:
    if e not in best or sc > best[e][1]:
        best[e] = (s, sc)
expected = [
    {"email": e, "signup": best[e][0], "score": best[e][1]} for e in sorted(best)
]

# --- load actual output and compare ---
with open("output.json", encoding="utf-8") as fh:
    actual = json.load(fh)

assert isinstance(actual, list), "output must be a JSON array"
assert actual == expected, f"MISMATCH\nexpected={expected}\nactual={actual}"

for rec in actual:
    assert set(rec) == {"email", "signup", "score"}, f"keys wrong: {set(rec)}"
    assert isinstance(rec["email"], str) and "@" in rec["email"]
    assert rec["email"] == rec["email"].lower(), "email not lowercase"
    assert isinstance(rec["score"], int) and not isinstance(rec["score"], bool)
    datetime.strptime(rec["signup"], "%Y-%m-%d")  # raises if not YYYY-MM-DD

emails = [r["email"] for r in actual]
assert emails == sorted(emails), "not sorted"
assert len(emails) == len(set(emails)), "duplicates present"

print(f"VALIDATION PASSED: {len(actual)} records")
print(f"dropped {len(body) - len(valid)} invalid rows; "
      f"{len(valid) - len(actual)} duplicates removed")
for r in actual:
    print(r)
