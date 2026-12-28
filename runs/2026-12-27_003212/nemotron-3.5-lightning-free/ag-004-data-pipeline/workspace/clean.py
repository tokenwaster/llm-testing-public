import csv
import json
from datetime import datetime

rows = []

with open('data.csv', 'r', newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row['email'].strip()
        signup = row['signup'].strip()
        score = row['score'].strip()

        # Rule 1: Drop invalid rows
        # Invalid if email contains no '@', email is empty, or score is empty
        if '@' not in email or email == '' or score == '':
            continue

        # Rule 2: Normalize emails to lowercase
        email = email.lower()

        # Rule 3: Normalize dates
        # signup is either YYYY-MM-DD (keep) or DD/MM/YYYY (convert)
        if '/' in signup:
            # DD/MM/YYYY format
            dt = datetime.strptime(signup, '%d/%m/%Y')
            signup = dt.strftime('%Y-%m-%d')
        # else: YYYY-MM-DD, keep as is

        # Rule 4 & 5: Collect for dedup and sort later
        rows.append({
            'email': email,
            'signup': signup,
            'score': int(score)
        })

# Rule 4: Deduplicate by email — keep only the row with the highest score
best = {}
for row in rows:
    email = row['email']
    if email not in best or row['score'] > best[email]['score']:
        best[email] = row

# Rule 5: Sort by email, ascending
result = sorted(best.values(), key=lambda r: r['email'])

# Output with exact keys: email (string), signup (string YYYY-MM-DD), score (integer)
output = [
    {
        'email': r['email'],
        'signup': r['signup'],
        'score': r['score']
    }
    for r in result
]

with open('output.json', 'w') as f:
    json.dump(output, f, indent=2)

print('Done. Output written to output.json')
print(json.dumps(output, indent=2))