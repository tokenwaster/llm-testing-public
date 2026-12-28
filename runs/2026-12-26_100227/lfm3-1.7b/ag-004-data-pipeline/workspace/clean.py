import csv
import json

def normalize_date(date_str):
    date_str = date_str.strip()
    if '/' in date_str:
        parts = date_str.split('/')
        day, month, year = parts[0], parts[1], parts[2]
        # Ensure two-digit month and day with leading zeros
        return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
    else:
        # Assume YYYY-MM-DD already
        return date_str

def main():
    rows = []
    with open('data.csv', 'r') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            if len(row) < 3:
                continue
            email_raw = row[0].strip()
            signup_raw = row[1].strip()
            score_raw = row[2].strip() if len(row) > 2 else ''
            
            # Rule 1: drop invalid rows
            if '@' not in email_raw or email_raw == '' or score_raw == '':
                continue
            
            normalized_email = email_raw.lower()
            # Normalize date (Rule 3)
            normalized_signup = normalize_date(signup_raw)
            
            rows.append({
                'email': normalized_email,
                'signup': normalized_signup,
                'score': int(score_raw)
            })
    
    # Rule 4: deduplicate by email, keep highest score
    best = {}
    for r in rows:
        email = r['email']
        if email not in best or r['score'] > best[email]['score']:
            best[email] = {'email': email, 'signup': r['signup'], 'score': r['score']}
    
    # Build result list
    result = []
    for data in best.values():
        result.append({
            'email': data['email'],
            'signup': data['signup'],
            'score': data['score']
        })
    
    # Rule 5: sort by email ascending
    result.sort(key=lambda x: x['email'])
    
    with open('output.json', 'w') as f:
        json.dump(result, f, indent=2)

if __name__ == '__main__':
    main()
