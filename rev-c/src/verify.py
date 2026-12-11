"""Switch-level check of the netlist (taken from the pad table, i.e. what is actually routed)
against Carrier's published relay chart and operating sequence."""
import itertools, json
from design import *

pin = {(p['ref'], p['pin']): netname(p) for p in PADS}
RELAYS = {r: ['1', '2'] for r in ('DR', 'CR2', 'FR2', 'FR1', 'PDR', 'CR1')}
SERIES = [(c['ref']) for c in COMPS if c['kind'] in ('res', 'diode') and c['ref'] not in ('D3', 'R2', 'R1', 'D2')]
COIL = {'DR': ('W2', 'C'), 'CR2': ('H1', 'C'), 'FR1': ('G1', 'FRET'), 'FR2': ('G2', 'FRET'), 'CR1': ('CR1IN', 'C')}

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
                a, b = pin[(r, k + '1')], pin[(r, k + ('4' if state[r] else '2'))]
                join(a, b)
        for t in tstat: join('R', t)
        if float_ok: join(pin[('PL2', '3')], pin[('PL2', '2')])
        if fpt_ok: join(pin[('PL2', '4')], pin[('PL2', '5')])
        hot = lambda n: find(n) == find('R')
        com = lambda n: find(n) == find('C')
        assert not hot('C'), '24 V shorted to common'
        new = {r: hot(i) and com(o) for r, (i, o) in COIL.items()}
        new['PDR'] = hot('O')
        if new == state: break
        state = new
    live = lambda n: find(n) == find('L1')
    out = dict(fan=[s for s, n in (('LOW', 'LO'), ('MED', 'MED'), ('HIGH', 'HI')) if live(n)],
               pump=live('PUMP'), Y1=hot('Y1'), heater=hot('HTR'),
               relays=sorted(r for r, v in state.items() if v))
    assert not any(find(a) == find(b) for a in HV for b in ('R', 'C', 'Y', 'G1', 'FRET')), 'HV/LV bridged'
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
# In rev C, PL3-1 and PL3-2 are L2 after the fuse (net L2F).
TRACED = {('PL1', '1'): 'L1', ('PL1', '3'): 'L2', ('PL1', '5'): 'C', ('PL1', '6'): 'R',
          ('PL2', '1'): 'C', ('PL2', '3'): 'R', ('PL2', '4'): 'Y', ('PL2', '10'): 'C',
          ('PL3', '1'): 'L2F', ('PL3', '2'): 'L2F', ('PL3', '4'): 'PUMP', ('PL3', '6'): 'L1',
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

# Rev C additions, stated independently of design.py: (part, pin) -> net, and which coil each indicator sits across.
REVC = {('F1', '1'): 'L2', ('F1', '2'): 'L2F', ('RV1', '1'): 'L1', ('RV1', '2'): 'L2F', ('RV2', '1'): 'PUMP', ('RV2', '2'): 'L1',
        ('U1', '1'): 'C', ('U1', '2'): 'TMN', ('U1', '3'): 'GATE', ('U1', '4'): 'VCC', ('U1', '5'): 'CONT', ('U1', '6'): 'TMN',
        ('U1', '7'): None, ('U1', '8'): 'VCC', ('Q1', 'S'): 'C', ('Q1', 'G'): 'GATE', ('Q1', 'D'): 'PDRD',
        ('Q2', 'S'): 'C', ('Q2', 'G'): 'OG', ('Q2', 'D'): 'RON', ('C2', '+'): 'TMN', ('C2', '-'): 'C'}
TWO_PIN = {'R1': {'TMN', 'VCC'}, 'R2': {'TMN', 'RON'}, 'R9': {'PDRP', 'VCC'}, 'DZ1': {'VCC', 'C'}, 'R10': {'OPK', 'OG'},
           'R11': {'OG', 'C'}, 'R12': {'GATE', 'C'}, 'C8': {'VCC', 'C'}, 'C9': {'OPK', 'C'}, 'C10': {'CONT', 'C'},
           'D2': {'O', 'OPK'}, 'D1': {'R', 'PDRS'}, 'R3': {'PDRS', 'PDRP'}, 'D3': {'PDRP', 'PDRD'}}
LEDS = {'LD1': ('R13', 'DR'), 'LD2': ('R14', 'FR1'), 'LD3': ('R15', 'CR2'), 'LD4': ('R16', 'FR2'), 'LD5': ('R17', 'PDR'), 'LD6': ('R18', 'CR1')}

def revc_check():
    bad = []
    have = {(p['ref'], p['pin']): p['net'] for p in PADS}
    for k, net in REVC.items():
        if have.get(k, 'missing') != net: bad.append(f'{k[0]}.{k[1]} is {have.get(k)}, expected {net}')
    for ref, nets in TWO_PIN.items():
        got = {p['net'] for p in PADS if p['ref'] == ref}
        if got != nets: bad.append(f'{ref} joins {got}, expected {nets}')
    if have[('PDR', '21')] != 'L1' or have[('PDR', '24')] != 'PUMP': bad.append('RV2 is not across the pump contact')
    for led, (res, relay) in LEDS.items():
        coil_p, coil_ret = have[(relay, 'A1')], have[(relay, 'A2')]
        node = have[(led, 'K')]
        if have[(led, 'A')] != coil_p: bad.append(f'{led} anode is {have[(led, "A")]}, coil feed is {coil_p}')
        if {have[(res, '1')], have[(res, '2')]} != {coil_ret, node}: bad.append(f'{res} does not return {led} to {coil_ret}')
        if sum(1 for p in PADS if p['net'] == node) != 2: bad.append(f'{node} has stray connections')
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
    rc = revc_check()
    for e in rc: print('BAD rev C wiring:', e)
    print(f'rev C wiring (fuse, varistors, timer, {len(LEDS)} indicators):', 'PASS' if not rc else f'{len(rc)} FAILED')
