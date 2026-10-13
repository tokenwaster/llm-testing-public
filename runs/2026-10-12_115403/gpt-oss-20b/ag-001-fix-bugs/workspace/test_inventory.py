from inventory import add_item, remove_item, total_value

def main():
    inv={}
    inv=add_item(inv,'apple',5)
    assert inv['apple']==5
    inv=add_item(inv,'apple',3)
    assert inv['apple']==8
    try:
        add_item(inv,'banana',-1)
    except ValueError: pass
    else: raise AssertionError('negative not error')
    inv=remove_item(inv,'apple',4)
    assert inv['apple']==4
    try:
        remove_item(inv,'orange',1)
    except KeyError: pass
    else: raise AssertionError('unknown not keyerror')
    try:
        remove_item(inv,'apple',10)
    except ValueError: pass
    else: raise AssertionError('over removal not error')
    inv=remove_item(inv,'apple',4)
    assert 'apple' not in inv
    inv={'banana':2}
    prices={'banana':3.5,'apple':1.0}
    assert total_value(inv,prices)==7.0
    inv={'cherry':10}
    assert total_value(inv,prices)==0
    print('ok')
if __name__=='__main__': main()
