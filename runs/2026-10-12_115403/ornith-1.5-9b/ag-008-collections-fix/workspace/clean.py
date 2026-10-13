import os
for f in os.listdir('.'):
    if f == 'run_tests.py':
        os.remove(f)
        print('removed', f)
