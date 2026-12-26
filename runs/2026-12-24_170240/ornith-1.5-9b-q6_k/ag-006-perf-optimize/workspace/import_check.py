import perf
print('import OK')
print([f for f in dir(perf) if not f.startswith('_')])
print('common_elements', perf.common_elements([1,2,2,3],[2,3,4]))
print('fib(10)', perf.fib(10))
print('count_pairs', perf.count_pairs([1,2,2,3,4,5],5))
print('dedupe', perf.dedupe_keep_order([1,2,2,3,1,4,3,5,2]))
