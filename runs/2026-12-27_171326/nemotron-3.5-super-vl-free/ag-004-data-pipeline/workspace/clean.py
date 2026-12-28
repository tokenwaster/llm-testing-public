import csv
import json
import re
from collections import defaultdict

rows = []
with open('data.csv', newline='') as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

# 1. Drop invalid rows: no @ in email, empty email, or empty score
valid = []
for r in rows:
    email = r['email'].strip()
    score = r['score'].strip()
    if not email or '@' not in email:
        continue
    if not score:
        continue
    valid.append({'email': email, 'signup': r['signup'].strip(), 'score': int(score)})

# 2. Normalize emails to lowercase
for r in valid:
    r['email'] = r['email'].lower()

# 3. Normalize dates to YYYY-MM-DD
def normalize_date(d):
    d = d.strip()
    if re.match(r'^\d{4}-\d{2}-\d{2}$', d):
        return d
    # DD/MM/YYYY
    m = re.match(r'^(\d{2})/(\d{2})/(\d{4})$', d)
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return d

for r in valid:
    r['signup'] = normalize_date(r['signup'])

# 4. Deduplicate by email, keep highest score
best = {}
for r in valid:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = r

# 5. Sort by email ascending
result = sorted(best.values(), key=lambda x: x['email'])

# Ensure score is integer
for r in result:
    r['score'] = int(r['score'])

with open('output.json', 'w') as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))