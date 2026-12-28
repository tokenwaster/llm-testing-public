import csv
import json
import re

def parse_date(s):
    s = s.strip()
    # YYYY-MM-DD
    if re.match(r'^\d{4}-\d{2}-\d{2}$', s):
        return s
    # DD/MM/YYYY
    if re.match(r'^\d{2}/\d{2}/\d{4}$', s):
        d, m, y = s.split('/')
        return f"{y}-{m:0>2}-{d:0>2}"
    return s

records = []
with open('data.csv', newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row['email'].strip()
        signup = row['signup'].strip()
        score = row['score'].strip()

        # Rule 1: drop invalid rows
        if '@' not in email or email == '':
            continue
        if score == '':
            continue

        # Rule 2: normalize email
        email = email.lower()

        # Rule 3: normalize date
        signup = parse_date(signup)

        records.append({
            'email': email,
            'signup': signup,
            'score': int(score),
        })

# Rule 4: dedupe by email, keep highest score
best = {}
for r in records:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = r

# Rule 5: sort by email ascending
result = sorted(best.values(), key=lambda r: r['email'])

with open('output.json', 'w') as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))