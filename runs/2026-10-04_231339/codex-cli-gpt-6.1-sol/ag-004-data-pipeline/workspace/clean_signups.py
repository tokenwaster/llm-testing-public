import csv
import json
from datetime import datetime
from pathlib import Path

records = {}
with Path('data.csv').open(newline='', encoding='utf-8-sig') as source:
    for row in csv.DictReader(source):
        email = row['email']
        if not email or '@' not in email or not row['score']:
            continue
        email = email.lower()
        signup = row['signup']
        if '/' in signup:
            signup = datetime.strptime(signup, '%d/%m/%Y').strftime('%Y-%m-%d')
        record = {'email': email, 'signup': signup, 'score': int(row['score'])}
        if email not in records or record['score'] > records[email]['score']:
            records[email] = record

output = [records[email] for email in sorted(records)]
Path('output.json').write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
loaded = json.loads(Path('output.json').read_text(encoding='utf-8'))
assert len(loaded) == 5
assert [r['email'] for r in loaded] == sorted(records)
assert all(set(r) == {'email', 'signup', 'score'} and isinstance(r['score'], int) for r in loaded)
print(Path('output.json').read_text(encoding='utf-8'))
