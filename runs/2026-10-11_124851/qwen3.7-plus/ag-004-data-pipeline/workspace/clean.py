import csv
import json
import re

rows = []
with open('data.csv', 'r', newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        email = row['email'].strip()
        signup = row['signup'].strip()
        score_str = row['score'].strip()
        
        # Step 1: Drop invalid rows
        # email empty
        if not email:
            continue
        # no @ in email
        if '@' not in email:
            continue
        # score empty
        if not score_str:
            continue
        
        # Step 2: Normalize email to lowercase
        email = email.lower()
        
        # Step 3: Normalize dates
        # Check if YYYY-MM-DD format
        if re.match(r'^\d{4}-\d{2}-\d{2}$', signup):
            # Already in correct format
            pass
        elif re.match(r'^\d{2}/\d{2}/\d{4}$', signup):
            # DD/MM/YYYY -> YYYY-MM-DD
            parts = signup.split('/')
            day, month, year = parts[0], parts[1], parts[2]
            signup = f"{year}-{month}-{day}"
        
        score = int(score_str)
        
        rows.append({
            'email': email,
            'signup': signup,
            'score': score
        })

# Step 4: Deduplicate by email, keep highest score
best = {}
for row in rows:
    email = row['email']
    if email not in best or row['score'] > best[email]['score']:
        best[email] = row

# Step 5: Sort by email ascending
result = sorted(best.values(), key=lambda x: x['email'])

# Write output
with open('output.json', 'w') as f:
    json.dump(result, f, indent=2)

print("Done. Output:")
print(json.dumps(result, indent=2))
