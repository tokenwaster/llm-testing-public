import csv, json
best = {}
for r in csv.DictReader(open('data.csv', newline='', encoding='utf-8-sig')):
    e = (r['email'] or '').strip()
    s = (r['score'] or '').strip()
    if not e or '@' not in e or not s:
        continue
    e = e.lower()
    d = r['signup'].strip()
    if '/' in d:
        dd, mm, yy = d.split('/')
        d = yy + '-' + mm + '-' + dd
    rec = {"email": e, "signup": d, "score": int(s)}
    if e not in best or rec["score"] > best[e]["score"]:
        best[e] = rec
json.dump(sorted(best.values(), key=lambda x: x["email"]), open('output.json', 'w'), indent=2)
