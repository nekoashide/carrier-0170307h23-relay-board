import sys, json
from route import *
first = ['DRM', 'CR2M', 'FR1M', 'FR2M', 'CR1M', 'PDRS', 'OPK']
rest = [n for n in NETS if n not in HV and n not in first and n not in ('C', 'R')]
rest.sort(key=hpwl)
base = rest + ['R', 'C']
kw = dict(via_cost=float(sys.argv[1]) if len(sys.argv) > 1 else 12.0)
prio = []
for it in range(14):
    order = ORDER_HV + first + prio + [n for n in base if n not in prio]
    routed, failed, TL, NV = run(outfile='routes_it.json', verbose=False, order=order, **kw)
    print(it, 'prio', prio, 'failed', failed, round(TL), NV, flush=True)
    if not failed:
        json.dump(dict(order=order, **kw), open('order_ok.json', 'w')); break
    for f in failed:
        if f in prio: prio.remove(f)
    prio = failed + prio
