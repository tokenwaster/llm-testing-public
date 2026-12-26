import csv, json
from datetime import datetime

records = {}
with open('data.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email_raw = row.get('email', '')
        score_raw = row.get('score', '')
        signup_raw = row.get('signup', '')

        # 1. Drop invalid rows
        if not email_raw or not email_raw.strip():
            continue
        if '@' not in email_raw:
            continue
        if not score_raw or not score_raw.strip():
            continue

        # 2. Normalize emails
        email = email_raw.strip().lower()

        # 3. Normalize dates
        signup_raw = signup_raw.strip()
        if '/' in signup_raw:
            # DD/MM/YYYY -> YYYY-MM-DD
            dt = datetime.strptime(signup_raw, '%d/%m/%Y')
            signup = dt.strftime('%Y-%m-%d')
        else:
            # YYYY-MM-DD keep as is (validate/normalize via parsing to be safe)
            dt = datetime.strptime(signup_raw, '%Y-%m-%d')
            signup = dt.strftime('%Y-%m-%d')

        score = int(score_raw.strip())

        # 4. Deduplicate by email, keep highest score
        if email not in records or score > records[email]['score']:
            records[email] = {'email': email, 'signup': signup, 'score': score}

# 5. Sort by email ascending
output = [records[k] for k in sorted(records.keys())]

with open('output.json', 'w', encoding='utf-8') as out:
    json.dump(output, out, indent=2)

print(json.dumps(output, indent=2))
