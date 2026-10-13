#!/usr/bin/env python3
"""Sanity checks on output.json."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "output.json").read_text())

assert isinstance(data, list), "top level must be a list"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
emails = []
for rec in data:
    assert set(rec) == {"email", "signup", "score"}, f"bad keys: {rec}"
    assert isinstance(rec["email"], str) and "@" in rec["email"]
    assert rec["email"] == rec["email"].lower(), f"not lowercase: {rec}"
    assert isinstance(rec["signup"], str) and DATE.match(rec["signup"]), rec
    assert isinstance(rec["score"], int) and not isinstance(rec["score"], bool), rec
    emails.append(rec["email"])

assert emails == sorted(emails), "not sorted by email"
assert len(emails) == len(set(emails)), "duplicate emails present"

expected = {
    "alice@example.com": ("2024-01-20", 88),
    "bob@mail.net": ("2024-02-15", 91),
    "carol@site.org": ("2024-03-02", 77),
    "frank@shop.co": ("2024-06-11", 64),
    "gina@lab.ai": ("2024-07-07", 70),
}
got = {r["email"]: (r["signup"], r["score"]) for r in data}
assert got == expected, f"mismatch:\n got={got}\nwant={expected}"

print("all checks passed:", len(data), "records")
