import csv
import json
from collections import defaultdict

def normalize_date(s):
    s = s.strip()
    if '-' in s:
        # assume YYYY-MM-DD
        parts = s.split('-')
        if len(parts) == 3 and len(parts[0]) == 4:
            y, m, d = parts
            return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    elif '/' in s:
        # assume DD/MM/YYYY
        parts = s.split('/')
        if len(parts) == 3 and len(parts[2]) == 4:
            d, m, y = parts
            return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    else:
        # fallback: keep as is
        return s

def main():
    input_path = 'data.csv'
    output_path = 'output.json'

    rows_by_email = defaultdict(list)  # email -> list of (signup_str, score_int)

    with open(input_path, 'r') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            if len(row) < 3:
                continue
            email = row[0].strip()
            signup_raw = row[1].strip()
            score_str = row[2].strip()

            # Rule 1: drop invalid rows (no '@', empty email, or empty score)
            if '@' not in email or email == '' or score_str == '':
                continue

            # Normalize email to lowercase
            email_norm = email.lower()

            # Normalize date
            signup_norm = normalize_date(signup_raw)

            # Score as int (unique per email, no ties)
            try:
                score = int(score_str)
            except ValueError:
                continue

            rows_by_email[email_norm].append((signup_norm, score))

    # Deduplicate: keep row with highest score for each email
    result = []
    for email, entries in rows_by_email.items():
        best = max(entries, key=lambda x: x[1])
        signup_str, score_val = best
        result.append({
            "email": email,
            "signup": signup_str,
            "score": score_val
        })

    # Sort by email ascending
    result.sort(key=lambda x: x["email"])

    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2)

if __name__ == '__main__':
    main()
