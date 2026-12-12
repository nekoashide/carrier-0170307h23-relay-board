"""Route the 24 V nets: one greedy pass, then rip-up-and-retry for whatever failed, then a refine pass."""
import json, math, sys, itertools
from route import *

VC = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
BIG_AT = sys.argv[2] if len(sys.argv) > 2 else 'mid'
DC = mk_dcost(1.0, 1.0, 1.0, 1.0)
nets = [n for n in NETS if n not in PREROUTE]
small = sorted([n for n in nets if len(NETS[n]) <= 3 and hpwl(n) < 12], key=hpwl)
big = ['C', 'VDD', 'R']
rest = sorted([n for n in nets if n not in small and n not in big], key=hpwl)
order = {'mid': small + big + rest, 'last': small + rest + ['R', 'VDD', 'C'], 'first': big + small + rest}[BIG_AT]

routed = {net: dict(segs=pre_segs(net), vias=[]) for net in PREROUTE}
def items_excl(excl):
    its = pad_items()
    for n, r in routed.items():
        if n not in excl: its += r['segs'] + r['vias']
    for n in PRESEED:
        if n not in routed and n not in excl: its += seed_segs(n)
    return its
def attempt(net, excl=()):
    res = route_net(net, items_excl(set(excl) | {net}), DC, True, lambda s: None, via_cost=VC)
    return None if res is None else dict(segs=res[0], vias=res[1])
failed = []
for net in order:
    r = attempt(net)
    if r is None: failed.append(net)
    else: routed[net] = r
print('greedy pass failed:', failed, flush=True)

def near(F):
    pts = [(p['x'], p['y']) for p in NETS[F]]
    def d(V):
        return min(min(math.hypot(s['a'][0] - x, s['a'][1] - y), math.hypot(s['b'][0] - x, s['b'][1] - y)) for s in routed[V]['segs'] for (x, y) in pts) if routed[V]['segs'] else 1e9
    return sorted([n for n in routed if n not in PREROUTE], key=d)

for rnd in range(2):
    if not failed: break
    still = []
    for F in failed:
        done = False
        cands = near(F)
        for k in (1, 2):
            pool = cands if k == 1 else cands[:10]
            for vs in itertools.combinations(pool, k):
                saved = {v: routed.pop(v) for v in vs}
                rF = attempt(F)
                if rF is None:
                    routed.update(saved); continue
                routed[F] = rF; ok = True; new = {}
                for v in vs:
                    rv = attempt(v)
                    if rv is None: ok = False; break
                    routed[v] = rv; new[v] = rv
                if ok:
                    print(f'  {F}: routed after ripping up {vs}', flush=True); done = True; break
                for v in new: routed.pop(v, None)
                routed.pop(F); routed.update(saved)
            if done: break
        if not done: still.append(F)
    if still == failed: failed = still; print('no progress'); break
    failed = still
    print('round', rnd, 'still failed:', failed, flush=True)
json.dump(routed, open(f'routes_ru_{BIG_AT}.json', 'w'))
TL = sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for r_ in routed.values() for s in r_['segs'])
print('result: failed', failed, 'length', round(TL), 'vias', sum(len(r_['vias']) for r_ in routed.values()))

if not failed:
    routed = refine(routed, [n for n in order], passes=4, lvc=(1.0, 1.0, 1.0, 1.0), via_cost=VC)
    json.dump(routed, open(f'routes_fin_{BIG_AT}.json', 'w'))
    TL = sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for r_ in routed.values() for s in r_['segs'])
    print('refined: length', round(TL), 'vias', sum(len(r_['vias']) for r_ in routed.values()))
