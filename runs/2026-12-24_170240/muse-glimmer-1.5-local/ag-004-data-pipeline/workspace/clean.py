import csv
import json
from datetime import datetime

records = {}

with open('data.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = (row.get('email') or '').strip()
        signup = (row.get('signup') or '').strip()
        score_raw = (row.get('score') or '').strip()

        # 1. Drop invalid rows
        if not email or '@' not in email or not score_raw:
            continue

        # 2. Normalize emails
        email = email.lower()

        # 3. Normalize dates
        if '/' in signup:
            # DD/MM/YYYY
            dt = datetime.strptime(signup, '%d/%m/%Y')
            signup_norm = dt.strftime('%Y-%m-%d')
        else:
            # YYYY-MM-DD keep as is (validate / normalize via parsing to be safe)
            dt = datetime.strptime(signup, '%Y-%m-%d')
            signup_norm = dt.strftime('%Y-%m-%d')

        score = int(score_raw)

        # 4. Deduplicate by email: keep highest score
        if email not in records or score > records[email]['score']:
            records[email] = {
                'email': email,
                'signup': signup_norm,
                'score': score,
            }

# 5. Sort by email ascending
output = [records[k] for k in sorted(records.keys())]

with open('output.json', 'w', encoding='utf-8') as out:
    json.dump(output, out, indent=2)

print(json.dumps(output, indent=2))
