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
        # invalid if email contains no @, email is empty, or score is empty
        if '@' not in email or email == '' or score == '':
            continue

        # Rule 2: Normalize emails to lowercase
        email = email.lower()

        # Rule 3: Normalize dates
        # signup is either YYYY-MM-DD (keep) or DD/MM/YYYY (convert)
        # Output format is always YYYY-MM-DD
        try:
            # Try YYYY-MM-DD format first
            date_obj = datetime.strptime(signup, '%Y-%m-%d')
            normalized_signup = date_obj.strftime('%Y-%m-%d')
        except ValueError:
            # Try DD/MM/YYYY format
            date_obj = datetime.strptime(signup, '%d/%m/%Y')
            normalized_signup = date_obj.strftime('%Y-%m-%d')

        # Rule 4: We'll deduplicate later, so store the row
        rows.append({
            'email': email,
            'signup': normalized_signup,
            'score': int(score)
        })

# Deduplicate by email: keep only the row with the highest score
# Scores are unique per email, no ties
deduped = {}
for row in rows:
    email = row['email']
    if email not in deduped or row['score'] > deduped[email]['score']:
        deduped[email] = row

# Sort by email, ascending
result = sorted(deduped.values(), key=lambda x: x['email'])

# Write output.json
with open('output.json', 'w') as f:
    json.dump(result, f, indent=2)

print("Done! output.json:")
print(json.dumps(result, indent=2))