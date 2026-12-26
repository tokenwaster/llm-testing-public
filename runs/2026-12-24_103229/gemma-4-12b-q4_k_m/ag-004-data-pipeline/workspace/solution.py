import csv
import json
from datetime import datetime

def solve():
    data = []
    with open('data.csv', mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = row['email'].strip()
            signup = row['signup'].strip()
            score_str = row['score'].strip()
            
            # Rule 1: Drop invalid rows
            # email contains no @, email is empty, or score is empty.
            if not email or '@' not in email or not score_str:
                continue
            
            # Rule 2: Normalize emails to lowercase.
            email = email.lower()
            
            # Rule 3: Normalize dates
            # YYYY-MM-DD (keep) or DD/MM/YYYY (convert)
            try:
                # Check if it is YYYY-MM-DD
                datetime.strptime(signup, '%Y-%m-%d')
                # if successful, it stays as is
            except ValueError:
                # Try DD/MM/YYYY
                try:
                    dt = datetime.strptime(signup, '%d/%m/%Y')
                    signup = dt.strftime('%Y-%m-%d')
                except ValueError:
                    # If neither, we can't process it (though the rule says it's one of the two)
                    pass
            
            score = int(score_str)
            data.append({'email': email, 'signup': signup, 'score': score})

    # Rule 4: Deduplicate by email (keep highest score)
    unique_data = {}
    for item in data:
        email = item['email']
        if email not in unique_data or item['score'] > unique_data[email]['score']:
            unique_data[email] = item

    # Rule 5: Sort by email ascending
    sorted_data = sorted(unique_data.values(), key=lambda x: x['email'])

    # Write result
    with open('output.json', 'w', encoding='utf-8') as f:
        json.dump(sorted_data, f)

if __name__ == "__main__":
    solve()
