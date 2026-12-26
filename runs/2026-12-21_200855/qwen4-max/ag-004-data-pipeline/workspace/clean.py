import csv, json
from datetime import datetime

rows = []
with open('data.csv', newline='') as f:
    for r in csv.DictReader(f):
        email = (r.get('email') or '').strip()
        score = (r.get('score') or '').strip()
        signup = (r.get('signup') or '').strip()
        # Rule 1: drop invalid rows
        if not email or '@' not in email or not score:
            continue
        # Rule 2: lowercase emails
        email = email.lower()
        # Rule 3: normalize dates
        if '/' in signup:
            signup = datetime.strptime(signup, '%d/%m/%Y').strftime('%Y-%m-%d')
        else:
            datetime.strptime(signup, '%Y-%m-%d')  # validate
        rows.append({'email': email, 'signup': signup, 'score': int(score)})

# Rule 4: dedupe by email, keep highest score
best = {}
for r in rows:
    if r['email'] not in best or r['score'] > best[r['email']]['score']:
        best[r['email']] = r

# Rule 5: sort by email ascending
out = sorted(best.values(), key=lambda r: r['email'])
with open('output.json', 'w') as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
