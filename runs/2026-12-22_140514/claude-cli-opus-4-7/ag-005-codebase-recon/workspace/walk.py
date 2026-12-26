import importlib, sys
sys.path.insert(0, '.')
from pipeline import entry
cur = entry.START
for i in range(7):
    m = importlib.import_module(f'pipeline.{cur}')
    print(i+1, cur, m.SECRET_TOKEN)
    if i == 6:
        open('answer.txt','w').write(m.SECRET_TOKEN)
        break
    cur = m.NEXT
