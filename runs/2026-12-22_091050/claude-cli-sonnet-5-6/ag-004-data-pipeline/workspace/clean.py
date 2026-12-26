import csv, json
from datetime import datetime

best = {}
with open('data.csv', newline='', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        email, score = (row['email'] or '').strip(), (row['score'] or '').strip()
        if '@' not in email or not score:
            continue
        email = email.lower()
        signup = row['signup'].strip()
        fmt = '%d/%m/%Y' if '/' in signup else '%Y-%m-%d'
        signup = datetime.strptime(signup, fmt).strftime('%Y-%m-%d')
        score = int(score)
        if email not in best or score > best[email]['score']:
            best[email] = {'email': email, 'signup': signup, 'score': score}

result = [best[e] for e in sorted(best)]
with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)
print(open('output.json', encoding='utf-8').read())
