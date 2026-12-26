import csv
import json
from datetime import datetime


def norm_date(s):
    s = s.strip()
    fmt = '%d/%m/%Y' if '/' in s else '%Y-%m-%d'
    return datetime.strptime(s, fmt).strftime('%Y-%m-%d')


best = {}
with open('data.csv', newline='', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        email = (row['email'] or '').strip().lower()
        score = (row['score'] or '').strip()
        if '@' not in email or not score:
            continue
        rec = {'email': email, 'signup': norm_date(row['signup']), 'score': int(score)}
        if email not in best or rec['score'] > best[email]['score']:
            best[email] = rec

out = [best[e] for e in sorted(best)]
with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2)

with open('output.json', encoding='utf-8') as f:
    print(f.read())
