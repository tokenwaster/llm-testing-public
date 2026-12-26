import csv, json

rows = []
with open('data.csv') as f:
    reader = csv.DictReader(f)
    for r in reader:
        email = r['email'].strip()
        signup = r['signup'].strip()
        score_str = r['score'].strip()
        # Rule 1: invalid if no @, empty email, or empty score
        if not ( '@' in email and email != '' ) or not score_str:
            continue
        try:
            score = int(score_str)
        except ValueError:
            continue
        # Normalize email lowercase
        email_norm = email.lower()
        # Date normalization: convert DD/MM/YYYY to YYYY-MM-DD if contains '/'
        if '/' in signup:
            parts = signup.split('/')
            d, m, y = parts[0].strip(), parts[1].strip(), parts[2].strip()
            date_conv = f"{y}-{m.zfill(2)}-{d.zfill(2)}"
        else:
            date_conv = signup
        rows.append({'email': email_norm, 'signup': date_conv, 'score': score})

# Deduplicate by email keep highest score
best = {}
for r in rows:
    e = r['email']
    if e not in best or r['score'] > best[e]['score']:
        best[e] = {'email': e, 'signup': r['signup'], 'score': r['score']}

result = [best[e] for e in sorted(best.keys())]
print(json.dumps(result, separators=(',', ':')))
