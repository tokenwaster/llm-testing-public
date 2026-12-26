import csv
import json
from datetime import datetime

best = {}
with open('data.csv', encoding='utf-8', newline='') as source:
    for row in csv.DictReader(source):
        if '@' not in row['email'] or row['score'] == '':
            continue
        email = row['email'].lower()
        signup = row['signup']
        if '/' in signup:
            signup = datetime.strptime(signup, '%d/%m/%Y').date().isoformat()
        score = int(row['score'])
        if email not in best or score > best[email]['score']:
            best[email] = {'email': email, 'signup': signup, 'score': score}

with open('output.json', 'w', encoding='utf-8') as destination:
    json.dump([best[email] for email in sorted(best)], destination, indent=2)
    destination.write('\n')
