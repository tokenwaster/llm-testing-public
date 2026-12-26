import json, re, csv

recs = json.load(open("output.json", encoding="utf-8"))
assert isinstance(recs, list)
for r in recs:
    assert set(r.keys()) == {"email", "signup", "score"}, r
    assert isinstance(r["email"], str) and "@" in r["email"]
    assert r["email"] == r["email"].lower() and r["email"] == r["email"].strip()
    assert isinstance(r["score"], int) and not isinstance(r["score"], bool)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["signup"]), r

emails = [r["email"] for r in recs]
assert emails == sorted(emails), "not sorted"
assert len(emails) == len(set(emails)), "duplicates remain"

expected = {
    "alice@example.com": ("2024-01-20", 88),
    "bob@mail.net": ("2024-02-15", 91),
    "carol@site.org": ("2024-03-02", 77),
    "frank@shop.co": ("2024-06-11", 64),
    "gina@lab.ai": ("2024-07-07", 70),
}
assert {r["email"]: (r["signup"], r["score"]) for r in recs} == expected
assert "dave-at-nowhere" not in emails and "erin@works.io" not in emails
assert "" not in emails
print("ALL CHECKS PASSED:", len(recs), "records")
