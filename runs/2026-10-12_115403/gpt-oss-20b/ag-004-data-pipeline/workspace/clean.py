import csv, json, re
from datetime import datetime

def parse_date(s):
    s=s.strip()
    if not s:
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except ValueError:
        try:
            return datetime.strptime(s, '%d/%m/%Y').date()
        except ValueError:
            return None

def main():
    rows=[]
    with open('data.csv',newline='') as f:
        reader=csv.DictReader(f)
        for r in reader:
            email=r['email'].strip() if 'email' in r else ''
            signup=r['signup'].strip() if 'signup' in r else ''
            score_str=r['score'].strip() if 'score' in r else ''
            # rule1
            if not email or '@' not in email or not score_str:
                continue
            try:
                score=int(score_str)
            except ValueError:
                continue
            email=email.lower()
            date=parse_date(signup)
            if date is None:
                continue
            rows.append({'email':email,'signup':date.isoformat(),'score':score})
    # deduplicate by email keeping highest score
    best={}
    for r in rows:
        e=r['email']
        if e not in best or r['score']>best[e]['score']:
            best[e]=r
    result=sorted(best.values(), key=lambda x:x['email'])
    with open('output.json','w') as f:
        json.dump(result,f,indent=2)
if __name__=='__main__':
    main()
