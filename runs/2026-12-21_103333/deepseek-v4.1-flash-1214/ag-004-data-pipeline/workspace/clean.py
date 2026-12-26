import csv, json, datetime

rows = list(csv.DictReader(open('data.csv', newline='', encoding='utf-8')))

def norm_date(s):
    s = s.strip()
    parts = s.split('-')
    if len(parts) == 3 and len(parts[0]) == 4:
        d = datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
    else:
        d, m, y = s.split('/')
        d = datetime.date(int(y), int(m), int(d))
    return d.isoformat()

best = {}
for r in rows:
    email = (r.get('email') or '').strip()
    score = (r.get('score') or '').strip()
    # 1. drop invalid rows
    if not email or '@' not in email or not score:
        continue
    # 2. normalize emails
    email = email.lower()
    # 3. normalize dates
    signup = norm_date(r.get('signup') or '')
    score_i = int(float(score))
    # 4. deduplicate by email, keep highest score
    if email not in best or score_i > best[email]['score']:
        best[email] = {'email': email, 'signup': signup, 'score': score_i}

# 5. sort by email ascending
out = sorted(best.values(), key=lambda x: x['email'])

with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2)
    f.write('\n')

print(json.dumps(out, indent=2))
