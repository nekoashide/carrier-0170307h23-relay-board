"""Switch-level check of the netlist (taken from the pad table, i.e. what is actually routed)
against Carrier's published relay chart and operating sequence."""
import itertools, json
from design import *

pin = {(p['ref'], p['pin']): netname(p) for p in PADS}
RELAYS = {'DR': ['1', '2'], 'CR2': ['1', '2'], 'FR2': ['1', '2'], 'FR1': ['1'], 'PDR': ['1'], 'CR1': ['1', '2', '3']}
SERIES = [(c['ref']) for c in COMPS if c['kind'] in ('res', 'diode') and c['ref'] not in ('D3', 'R2', 'R1', 'D2')]
COILIN = {'DR': 'W2', 'CR2': 'H1', 'FR1': 'FR1IN', 'FR2': 'FR2IN', 'CR1': 'CR1IN'}

def solve(tstat, float_ok=True, fpt_ok=True):
    state = {r: False for r in RELAYS}
    for _ in range(12):
        par = {}
        def find(a):
            par.setdefault(a, a)
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        def join(a, b): par[find(a)] = find(b)
        for r, poles in RELAYS.items():
            for k in poles:
                join(pin[(r, k + '1')], pin[(r, k + ('4' if state[r] else '2'))])
        for t in tstat: join('R', t)                       # thermostat closes R to these terminals
        if float_ok: join(pin[('PL2', '3')], pin[('PL2', '2')])   # condensate switch / factory jumper
        if fpt_ok: join(pin[('PL2', '4')], pin[('PL2', '5')])     # freeze-protection thermostat
        hot = lambda n: find(n) == find('R')
        new = {r: hot(COILIN[r]) for r in COILIN}
        new['PDR'] = hot('O')                              # after the on-delay
        if new == state: break
        state = new
    live = lambda n: find(n) == find('L1')
    out = dict(fan=[s for s, n in (('LOW', 'LO'), ('MED', 'MED'), ('HIGH', 'HI')) if live(n)],
               pump=live('PUMP'), Y1=hot('Y1'), heater=hot('HTR'),
               relays=sorted(r for r, v in state.items() if v))
    # isolation: line and 24 V nets must never be joined
    assert not any(find(a) == find(b) for a in HV for b in ('R', 'C', 'Y', 'G1')), 'HV/LV bridged'
    return out

CASES = [
    ('idle (R only)', [], {}, dict(fan=[], pump=False, Y1=False, heater=False)),
    ('fan LOW  (G1)', ['G1'], {}, dict(fan=['LOW'])),
    ('fan MED  (G1+G2)', ['G1', 'G2'], {}, dict(fan=['MED'])),
    ('fan HIGH (G2)', ['G2'], {}, dict(fan=['HIGH'])),
    ('cooling (Y+O+G1)', ['Y', 'O', 'G1'], {}, dict(fan=['LOW'], Y1=True, pump=True)),
    ('cooling, freeze stat open', ['Y', 'O', 'G1'], dict(fpt_ok=False), dict(fan=['LOW'], Y1=False)),
    ('cooling, condensate switch open', ['Y', 'O', 'G2'], dict(float_ok=False), dict(fan=[], Y1=False)),
    ('heating (Y+H1+G2)', ['Y', 'H1', 'G2'], {}, dict(fan=['HIGH'], Y1=True, pump=False)),
    ('heating, freeze stat open', ['Y', 'H1', 'G1'], dict(fpt_ok=False), dict(fan=['LOW'], Y1=True)),
    ('heating, condensate switch open', ['Y', 'H1', 'G1'], dict(float_ok=False), dict(fan=['LOW'], Y1=True)),
    ('aux heat (H2)', ['H2', 'G2'], {}, dict(heater=True, fan=['HIGH'])),
    ('defrost (W2 with H2+G2)', ['W2', 'H2', 'G2', 'Y', 'H1'], {}, dict(heater=False, fan=[], Y1=True)),
]
# Connector pins confirmed by tracing the copper on photos of original boards (see FINDINGS.md).
TRACED = {('PL1', '1'): 'L1', ('PL1', '3'): 'L2', ('PL1', '5'): 'C', ('PL1', '6'): 'R',
          ('PL2', '1'): 'C', ('PL2', '3'): 'R', ('PL2', '4'): 'Y', ('PL2', '10'): 'C',
          ('PL3', '1'): 'L2', ('PL3', '2'): 'L2', ('PL3', '4'): 'PUMP', ('PL3', '6'): 'L1',
          ('PL3', '7'): 'HI', ('PL3', '8'): 'MED', ('PL3', '9'): 'LO',
          ('TB1', 'L1'): 'L1', ('TB1', 'L2'): 'L2'}
SPARE = [('PL2', '6'), ('PL2', '9'), ('PL3', '5')]      # no copper on either side of the original

def pinmap_check():
    bad = []
    have = {(p['ref'], p['pin'].rstrip('ab')): p['net'] for p in PADS}
    for k, net in TRACED.items():
        if have.get(k) != net: bad.append(f'{k[0]}-{k[1]} is {have.get(k)}, original is {net}')
    for k in SPARE:
        if have.get(k) is not None: bad.append(f'{k[0]}-{k[1]} is {have.get(k)}, original is unconnected')
    tb2 = [have[('TB2', str(i))] for i in range(1, 11)]
    if tb2 != ['G2', 'G1', 'Y1', 'Y', 'R', 'O', 'C', 'W2', 'H1', 'H2']: bad.append(f'TB2 order {tb2}')
    return bad

if __name__ == '__main__':
    bad = 0; rows = []
    for name, t, kw, exp in CASES:
        got = solve(t, **kw)
        ok = all(got[k] == v for k, v in exp.items())
        bad += not ok
        rows.append((name, got, ok))
        print(f"{'ok ' if ok else 'BAD'} {name:34s} fan={','.join(got['fan']) or '-':5s} Y1={int(got['Y1'])} pump={int(got['pump'])} heater={int(got['heater'])} relays={got['relays']}")
    print('logic check:', 'PASS' if not bad else f'{bad} FAILED')
    pm = pinmap_check()
    for e in pm: print('BAD pin map:', e)
    print(f'connector pin map vs traced original ({len(TRACED)} pins, {len(SPARE)} spares, TB2 order):', 'PASS' if not pm else f'{len(pm)} FAILED')
