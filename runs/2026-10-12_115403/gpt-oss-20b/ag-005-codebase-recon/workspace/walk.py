import importlib
import sys
from pathlib import Path

def main():
    # load entry
    from pipeline.entry import START
    curr = START
    for i in range(7):
        module = importlib.import_module(f"pipeline.{curr}")
        print(i+1, curr)
        if i==6:
            token=getattr(module,'SECRET_TOKEN')
            Path('answer.txt').write_text(token)
            return
        next_mod=getattr(module,'NEXT')
        curr=next_mod
if __name__=='__main__':
    main()
