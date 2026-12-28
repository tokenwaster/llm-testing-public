import csv
import json
from datetime import datetime

# Read CSV
rows = []
with open('data.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

# Step 1: Drop invalid rows
# Invalid if: email contains no @, email is empty, or score is empty
valid_rows = []
for row in rows:
    email = row['email'].strip()
    score = row['score'].strip()
    
    # Check invalid conditions
    if not email or ('@' not in email) or (score == ''):
        continue
    
    valid_rows.append(row)

# Step 2: Normalize emails to lowercase
for row in valid_rows:
    row['email'] = row['email'].strip().lower()

# Step 3: Normalize dates
def normalize_date(date_str):
    # Try DD/MM/YYYY format
    try:
        # Check if it looks like DD/MM/YYYY (has '/' and day first)
        parts = date_str.split('/')
        if len(parts) == 3:
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
            # Convert to YYYY-MM-DD
            return f"{year:04d}-{month:02d}-{day:02d}"
    except (ValueError, IndexError):
        pass
    # Already YYYY-MM-DD or other, keep as is
    return date_str

for row in valid_rows:
    row['signup'] = normalize_date(row['signup'].strip())

# Step 4: Deduplicate by email - keep highest score
dedup = {}
for row in valid_rows:
    email = row['email']
    score = int(row['score'])
    signup = row['signup']
    
    if email not in dedup or score > dedup[email]['score']:
        dedup[email] = {
            'email': email,
            'signup': signup,
            'score': score
        }

# Step 5: Sort by email ascending
result = sorted(dedup.values(), key=lambda x: x['email'])

# Write output JSON
with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)

print("Done! Output written to output.json")
print(json.dumps(result, indent=2))