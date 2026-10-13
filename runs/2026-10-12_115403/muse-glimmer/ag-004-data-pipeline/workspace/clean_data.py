import csv
import json
import re
from pathlib import Path

input_path = Path('data.csv')
output_path = Path('output.json')

def normalize_date(date_str):
    date_str = date_str.strip()
    # YYYY-MM-DD
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', date_str):
        return date_str
    # DD/MM/YYYY
    m = re.fullmatch(r'(\d{2})/(\d{2})/(\d{4})', date_str)
    if m:
        day, month, year = m.groups()
        return f'{year}-{month}-{day}'
    # fallback: return as is
    return date_str

records = {}
with input_path.open(newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row.get('email', '').strip()
        signup = row.get('signup', '').strip()
        score_str = row.get('score', '').strip()

        # Rule 1: drop invalid rows
        if not email or '@' not in email:
            continue
        if not score_str:
            continue

        try:
            score = int(score_str)
        except ValueError:
            continue

        # Rule 2: normalize email
        email_norm = email.lower()

        # Rule 3: normalize date
        signup_norm = normalize_date(signup)

        # Rule 4: deduplicate by email, keep highest score
        if email_norm not in records or score > records[email_norm]['score']:
            records[email_norm] = {
                'email': email_norm,
                'signup': signup_norm,
                'score': score
            }

# Rule 5: sort by email ascending
sorted_records = [records[email] for email in sorted(records.keys())]

# Ensure keys exactly as required
output = []
for rec in sorted_records:
    output.append({
        'email': rec['email'],
        'signup': rec['signup'],
        'score': rec['score']
    })

with output_path.open('w') as f:
    json.dump(output, f, indent=2)

print(json.dumps(output, indent=2))
