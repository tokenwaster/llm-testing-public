import csv, json, re

# Read raw rows from data.csv (skip header)
rows = []
with open('data.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row['email'].strip()
        signup = row['signup'].strip()
        score_str = row['score'].strip()

        # Rule 1: invalid rows
        if '@' not in email or email == '' or score_str == '':
            continue

        # Normalize emails to lowercase
        email_norm = email.lower()

        # Normalize dates: YYYY-MM-DD or DD/MM/YYYY -> YYYY-MM-DD
        if re.match(r'\d{4}-\d{2}-\d{2}', signup):
            signup_norm = signup  # keep as is
        elif re.match(r'\d{2}/\d{2}/\d{4}', signup):
            # DD/MM/YYYY -> YYYY-MM-DD
            d, m, y = signup.split('/')
            signup_norm = f"{y}-{m}-{d}"
        else:
            continue  # invalid date format? but keep as is? assume valid

        rows.append({
            'email': email_norm,
            'signup': signup_norm,
            'score': int(score_str)
        })

# Deduplicate by email: keep highest score
best = {}
for r in rows:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = r

result = sorted([{'email': k, 'signup': v['signup'], 'score': v['score']} for k, v in best.items()], key=lambda x: x['email'])

print(json.dumps(result, indent=2))
