import csv, json

with open('data.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# 1. Drop invalid rows
valid = []
for r in reader if False else rows:
    email = (r.get('email') or '').strip()
    score = (r.get('score') or '').strip()
    signup = (r.get('signup') or '').strip()
    if not email or '@' not in email:
        continue
    if not score:
        continue
    valid.append({'email': email, 'signup': signup, 'score': score})

# 2. Normalize emails
for r in valid:
    r['email'] = r['email'].lower()

# 3. Normalize dates
def norm_date(s):
    s = s.strip()
    if '/' in s:
        dd, mm, yyyy = s.split('/')
        return f"{yyyy}-{mm.zfill(2)}-{dd.zfill(2)}"
    return s

for r in valid:
    r['signup'] = norm_date(r['signup'])
    r['score'] = int(r['score'].strip())

# 4. Deduplicate by email, keep highest score
best = {}
for r in valid:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = r

records = list(best.values())

# 5. Sort by email ascending
records.sort(key=lambda x: x['email'])

with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(records, f, indent=2)

print(f"Wrote {len(records)} records")
print(json.dumps(records, indent=2))
