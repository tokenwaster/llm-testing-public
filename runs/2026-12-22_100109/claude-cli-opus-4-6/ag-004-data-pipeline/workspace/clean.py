import csv, json

rows = []
with open('data.csv', newline='') as f:
    for r in csv.DictReader(f):
        email = r['email'].strip()
        score = r['score'].strip()
        if not email or '@' not in email or not score:
            continue
        email = email.lower()
        d = r['signup'].strip()
        if '/' in d:
            dd, mm, yyyy = d.split('/')
            d = f'{yyyy}-{mm}-{dd}'
        rows.append({'email': email, 'signup': d, 'score': int(score)})

best = {}
for r in rows:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = r

result = sorted(best.values(), key=lambda x: x['email'])

with open('output.json', 'w') as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
