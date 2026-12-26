import csv
import json

rows = []
with open('data.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row.get('email', '').strip()
        signup = row.get('signup', '').strip()
        score_str = row.get('score', '').strip()

        # 1. Drop invalid rows: no '@', empty email, or empty score
        if '@' not in email or not email or not score_str:
            continue

        # 2. Normalize emails to lowercase
        email = email.lower()

        # 3. Normalize dates: YYYY-MM-DD or DD/MM/YYYY -> YYYY-MM-DD
        if '/' in signup:
            parts = signup.split('/')
            if len(parts) == 3:
                dd, mm, yyyy = parts
                signup = f"{yyyy}-{mm.zfill(2)}-{dd.zfill(2)}"
        # else keep as is

        # 4. Deduplicate by email: keep highest score
        # We'll collect all rows per email and pick the max score

        rows.append({
            'email': email,
            'signup': signup,
            'score': int(score_str),
        })

# Deduplicate: keep row with highest score per email
best = {}
for r in rows:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = r

# 5. Sort by email ascending
sorted_rows = sorted(best.values(), key=lambda r: r['email'])

# Write output
with open('output.json', 'w') as f:
    json.dump(sorted_rows, f, indent=2)

print("Done. Output written to output.json")
