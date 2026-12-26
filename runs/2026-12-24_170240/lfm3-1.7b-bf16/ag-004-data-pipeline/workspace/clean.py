import csv
import json
from datetime import datetime

def normalize_email(email):
    return email.strip().lower()

def normalize_date(date_str):
    date_str = date_str.strip()
    if '/' in date_str:
        # DD/MM/YYYY
        d, m, y = date_str.split('/')
        dt = datetime(int(y), int(m), int(d))
        return dt.strftime('%Y-%m-%d')
    else:
        # assume YYYY-MM-DD already
        return date_str.strip()

def main():
    rows = []
    with open('data.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = row['email'].strip()
            signup = row['signup'].strip()
            score_str = row['score'].strip()

            # Rule 1: drop invalid rows
            if not email or '@' not in email or score_str == '':
                continue

            # Normalize email (lowercase)
            norm_email = normalize_email(email)

            # Check score is valid integer? It's given as string; we need to parse int.
            try:
                score = int(score_str)
            except ValueError:
                # if not integer, treat as invalid? The rule says scores are unique per email,
                # but doesn't specify. We'll drop rows with non-integer score?
                # Let's check: row6 erin@works.io had empty score -> dropped already.
                continue

            # Normalize date
            signup_norm = normalize_date(signup)

            rows.append({
                'email': norm_email,
                'signup': signup_norm,
                'score': score
            })

    # Deduplicate by email: keep highest score per normalized email
    best = {}
    for rec in rows:
        em = rec['email']
        if em not in best or rec['score'] > best[em]['score']:
            best[em] = rec

    # Build final list
    result = []
    for em, rec in best.items():
        result.append({
            'email': em,
            'signup': rec['signup'],
            'score': rec['score']
        })

    # Sort by email ascending
    result.sort(key=lambda x: x['email'])

    with open('output.json', 'w') as f:
        json.dump(result, f, indent=2)

if __name__ == '__main__':
    main()
