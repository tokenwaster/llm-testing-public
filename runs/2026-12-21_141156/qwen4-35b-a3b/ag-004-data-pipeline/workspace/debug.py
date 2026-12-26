import csv
with open('data.csv', newline='') as f:
    for r in csv.DictReader(f):
        print(repr(r))
