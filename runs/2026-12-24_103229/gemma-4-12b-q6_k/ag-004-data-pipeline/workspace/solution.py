import csv
import json
from datetime import datetime

def clean_data(input_file, output_file):
    raw_data = []
    with open(input_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_data.append(row)

    cleaned_data = []

    # 1. Drop invalid rows
    for row in raw_data:
        email = row.get('email', '').strip()
        score = row.get('score', '').strip()
        
        if not email or '@' not in email or not score:
            continue
        
        cleaned_data.append({
            'email': email,
            'signup': row.get('signup', '').strip(),
            'score': int(score)
        })

    # 2. Normalize emails
    for row in cleaned_data:
        row['email'] = row['email'].lower()

    # 3. Normalize dates
    for row in cleaned_data:
        date_str = row['signup']
        try:
            # Try YYYY-MM-DD
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            row['signup'] = dt.strftime('%Y-%m-%d')
        except ValueError:
            try:
                # Try DD/MM/YYYY
                dt = datetime.strptime(date_str, '%d/%m/%Y')
                row['signup'] = dt.strftime('%Y-%m-%d')
            except ValueError:
                # If neither format matches, skip this row?
                # The instructions say "signup values are either YYYY-MM-DD or DD/MM/YYYY"
                # So we can assume they are one of those.
                continue

    # 4. Deduplicate by email (keep highest score)
    unique_emails = {}
    for row in cleaned_data:
        email = row['email']
        score = row['score']
        if email not in unique_emails or score > unique_emails[email]['score']:
            unique_emails[email] = row

    deduplicated = list(unique_emails.values())

    # 5. Sort by email ascending
    deduplicated.sort(key=lambda x: x['email'])

    # Final keys check: "email", "signup", "score"
    final_output = []
    for item in deduplicated:
        final_output.append({
            "email": item['email'],
            "signup": item['signup'],
            "score": item['score']
        })

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_output, f, indent=2)

if __name__ == "__main__":
    clean_data('data.csv', 'output.json')
