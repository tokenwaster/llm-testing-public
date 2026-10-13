import csv
import json
import re
from pathlib import Path

ws = Path(__file__).resolve().parent
rows = list(csv.DictReader((ws / "data.csv").open(encoding="utf-8", newline="")))

DMY = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def norm_date(value: str) -> str:
    value = value.strip()
    if ISO.match(value):
        return value
    m = DMY.match(value)
    if m:
        d, mo, y = m.groups()
        return f"{y}-{mo}-{d}"
    raise ValueError(f"unrecognised date: {value!r}")


best: dict[str, dict] = {}
for row in rows:
    email = row["email"].strip().lower()
    score_raw = row["score"].strip()
    if not email or "@" not in email or not score_raw:
        continue
    rec = {"email": email, "signup": norm_date(row["signup"]), "score": int(score_raw)}
    if email not in best or rec["score"] > best[email]["score"]:
        best[email] = rec

out = [best[k] for k in sorted(best)]
(ws / "output.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out, indent=2))
