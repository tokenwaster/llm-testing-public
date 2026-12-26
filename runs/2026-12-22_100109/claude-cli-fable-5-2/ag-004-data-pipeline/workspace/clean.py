import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def norm_date(s):
    s = s.strip()
    if '/' in s:
        d, m, y = s.split('/')
        return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    return s


def main():
    best = {}
    with open(os.path.join(HERE, 'data.csv'), newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            email = (row.get('email') or '').strip()
            score = (row.get('score') or '').strip()
            signup = (row.get('signup') or '').strip()
            if not email or '@' not in email or not score:
                continue
            email = email.lower()
            rec = {'email': email, 'signup': norm_date(signup), 'score': int(score)}
            if email not in best or rec['score'] > best[email]['score']:
                best[email] = rec
    out = sorted(best.values(), key=lambda r: r['email'])
    with open(os.path.join(HERE, 'output.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
