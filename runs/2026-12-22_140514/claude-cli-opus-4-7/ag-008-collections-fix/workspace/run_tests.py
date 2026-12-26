import sys, traceback
sys.path.insert(0, '.')
from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

tests = []
def t(name, fn):
    tests.append((name, fn))

t('chunk', lambda: chunk([1,2,3,4,5],2)==[[1,2],[3,4],[5]] and chunk([],3)==[])
t('flatten', lambda: flatten([1,[2,3],[4],5])==[1,2,3,4,5] and flatten(['ab',['c']])==['ab','c'])
t('group_by', lambda: group_by([1,2,3,4],lambda x:x%2)=={1:[1,3],0:[2,4]})
t('take_while', lambda: take_while([2,4,5,6],lambda x:x%2==0)==[2,4] and take_while([1,2],lambda x:x>5)==[])
t('unique_values', lambda: sorted(unique([3,1,3,2,1]))==[1,2,3])
t('unique_order', lambda: unique([3,1,3,2,1])==[3,1,2])
def pu():
    y,n=partition([1,2,3,4],lambda x:x>2)
    return sorted(y+n)==[1,2,3,4]
t('partition_union', pu)
def po():
    y,n=partition([1,2,3,4],lambda x:x>2)
    return y==[3,4] and n==[1,2]
t('partition_orient', po)
t('windows_first', lambda: windows([1,2,3,4],2)[0]==[1,2])
t('windows_complete', lambda: windows([1,2,3,4],2)==[[1,2],[2,3],[3,4]])

for n,f in tests:
    try:
        print(n, 'PASS' if f() else 'FAIL')
    except Exception as e:
        print(n, 'ERR', e)
