x = {1, 2}
s = set()
try:
    print('contains:', x in s)
except Exception as e:
    print('contains raised', type(e).__name__, e)
try:
    s.add(x)
    print('add ok')
except Exception as e:
    print('add raised', type(e).__name__, e)

f = frozenset({3})
try:
    print('f contains:', x in f)
except Exception as e:
    print('f contains raised', type(e).__name__, e)
try:
    print('hash set:', hash(x))
except Exception as e:
    print('hash raised', type(e).__name__, e)

class Un:
    __hash__ = None
u = Un()
try:
    print('un contains:', u in s)
except Exception as e:
    print('un contains raised', type(e).__name__, e)
