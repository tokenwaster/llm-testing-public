import csv
import json
from datetime import datetime
from pathlib import Path

best = {}
with open('data.csv', newline='') as f:
    for row in csv.DictReader(f):
        if '@' not in row['email'] or not row['score']:
            continue
        email = row['email'].lower()
        signup = row['signup']
        if '/' in signup:
            signup = datetime.strptime(signup, '%d/%m/%Y').date().isoformat()
        score = int(row['score'])
        if email not in best or score > best[email]['score']:
            best[email] = dict(email=email, signup=signup, score=score)
records = [best[email] for email in sorted(best)]
out = Path('output.json')
out.write_text(json.dumps(records, indent=2) + '\n')
assert json.loads(out.read_text()) == records
print(len(records), 'records verified')
