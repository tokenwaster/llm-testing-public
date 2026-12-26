import csv, json

rows = []
with open('data.csv', newline='') as f:
    for r in csv.DictReader(f):
        email = (r['email'] or '').strip()
        signup = (r['signup'] or '').strip()
        score = (r['score'] or '').strip()
        # Rule 1: drop invalid rows
        if not email or '@' not in email or not score:
            continue
        email = email.lower()  # Rule 2
        # Rule 3: normalize dates
        if '/' in signup:
            dd, mm, yyyy = signup.split('/')
            date = f"{yyyy}-{mm}-{dd}"
        else:
            date = signup  # already YYYY-MM-DD
        rows.append({'email': email, 'signup': date, 'score': int(score)})

# Rule 4: dedupe by email, keep highest score
best = {}
for r in rows:
    cur = best.get(r['email'])
    if cur is None or r['score'] > cur['score']:
        best[r['email']] = r

# Rule 5: sort by email ascending
out = sorted(best.values(), key=lambda r: r['email'])

with open('output.json', 'w') as f:
    json.dump(out, f, indent=2)

print(json.dumps(out, indent=2))
