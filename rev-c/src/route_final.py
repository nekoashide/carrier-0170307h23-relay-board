"""Rev C: route with the net order found by try_iter.py (failed nets promoted until everything fits), then refine."""
import json, math
from route import *
o = json.load(open('order_ok.json')); order = o.pop('order')
routed, failed, TL, NV = run(outfile='routes_ok.json', verbose=False, order=order, **o)
assert not failed, failed
routed = refine(routed, order, passes=5)
json.dump(routed, open('routes.json', 'w'))
TL = sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for r_ in routed.values() for s in r_['segs'])
print('final', round(TL), 'mm', sum(len(r_['vias']) for r_ in routed.values()), 'vias')
