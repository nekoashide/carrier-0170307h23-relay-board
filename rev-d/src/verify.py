"""Rev D checks, all read from the pad table (what is actually routed):
1 switch-level behaviour against Carrier's relay chart, 2 connector pin map against the traced original,
3 rev D wiring stated a second time by hand, 4 direction of every diode."""
import itertools, json
from design import *

pin = {(p['ref'], p['pin']): netname(p) for p in PADS}
have = {(p['ref'], p['pin']): p['net'] for p in PADS}
RELAYS = ('DR', 'CR2', 'FR2', 'FR1', 'PDR', 'CR1')
COIL = {'DR': ('W2', 'C'), 'CR2': ('H1', 'C'), 'FR1': ('G1', 'FRET'), 'FR2': ('G2', 'FRET'), 'CR1': ('CR1IN', 'C')}

def solve(tstat, float_ok=True, fpt_ok=True, f1=True, f2=True, f3=True):
    state = {r: False for r in RELAYS}
    for _ in range(12):
        par = {}
        def find(a):
            par.setdefault(a, a)
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        def join(a, b): par[find(a)] = find(b)
        for r in RELAYS:
            for k in '12':
                join(pin[(r, k + '1')], pin[(r, k + ('4' if state[r] else '2'))])
        if f1: join(pin[('F1', '1')], pin[('F1', '2')])
        if f2: join(pin[('F2', '1')], pin[('F2', '2')])
        if f3: join(pin[('F3', '1')], pin[('F3', '2')])
        # the transformer on PL1: 24 V appears on pins 5/6 only if both primary pins reach the line
        xfmr = find(pin[('PL1', '1')]) == find('L1') and find(pin[('PL1', '3')]) == find('L2')
        SRC = pin[('PL1', '6')]
        for t in tstat: join('R', t)
        if float_ok: join(pin[('PL2', '3')], pin[('PL2', '2')])
        if fpt_ok: join(pin[('PL2', '4')], pin[('PL2', '5')])
        hot = lambda n: xfmr and find(n) == find(SRC)
        com = lambda n: find(n) == find('C')
        assert find(SRC) != find('C'), '24 V shorted to common'
        new = {r: hot(i) and com(o) for r, (i, o) in COIL.items()}
        new['PDR'] = hot('O') and hot('R')
        if new == state: break
        state = new
    live = lambda n: find(n) == find('L1')
    out = dict(fan=[s for s, n in (('LOW', 'LO'), ('MED', 'MED'), ('HIGH', 'HI')) if live(n)],
               pump=live('PUMP'), Y1=hot('Y1'), heater=hot('HTR'), lamp24=hot('R'),
               relays=sorted(r for r, v in state.items() if v))
    lv = [n for n in NETS if not is_hv(n)]
    assert not any(find(a) == find(b) for a in HV for b in lv), 'line and 24 V bridged'
    assert find('L1') != find('L2'), 'L1 shorted to L2'
    return out

CASES = [
    ('idle (R only)', [], {}, dict(fan=[], pump=False, Y1=False, heater=False, lamp24=True)),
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
    # rev D protection
    ('F1 open (L2 leg), cooling call', ['Y', 'O', 'G1'], dict(f1=False), dict(lamp24=False, Y1=False, relays=[])),
    ('F2 open (L1 leg), cooling call', ['Y', 'O', 'G1'], dict(f2=False), dict(lamp24=False, fan=[], pump=False, relays=[])),
    ('F3 tripped (24 V overload)', ['Y', 'O', 'G1'], dict(f3=False), dict(lamp24=False, fan=[], pump=False, relays=[])),
]
# Connector pins confirmed by tracing the copper on photos of original boards. Rev D puts a fuse in each line leg and a
# resettable fuse in the 24 V feed, so three nets are renamed; the check maps them back and proves each fuse is in that path.
BEHIND = {'L1F': ('L1', 'F2'), 'L2F': ('L2', 'F1'), 'RIN': None}
TRACED = {('PL1', '1'): 'L1', ('PL1', '3'): 'L2', ('PL1', '5'): 'C', ('PL1', '6'): 'R',
          ('PL2', '1'): 'C', ('PL2', '3'): 'R', ('PL2', '4'): 'Y', ('PL2', '10'): 'C',
          ('PL3', '1'): 'L2', ('PL3', '2'): 'L2', ('PL3', '4'): 'PUMP', ('PL3', '6'): 'L1',
          ('PL3', '7'): 'HI', ('PL3', '8'): 'MED', ('PL3', '9'): 'LO', ('TB1', 'L1'): 'L1', ('TB1', 'L2'): 'L2'}
SPARE = [('PL2', '6'), ('PL2', '9'), ('PL3', '5')]

def pinmap_check():
    bad = []
    for ref, a, b in (('F1', 'L2', 'L2F'), ('F2', 'L1', 'L1F'), ('F3', 'RIN', 'R')):
        if {have[(ref, '1')], have[(ref, '2')]} != {a, b}: bad.append(f'{ref} does not join {a} and {b}')
    canon = {'L1F': 'L1', 'L2F': 'L2', 'RIN': 'R'}
    for k, net in TRACED.items():
        got = have.get(k)
        if k == ('PL1', '6'):
            if got != 'RIN': bad.append('PL1-6 should feed F3')
            continue
        if canon.get(got, got) != net: bad.append(f'{k[0]}-{k[1]} is {got}, original is {net}')
    for k in SPARE:
        if have.get(k) is not None: bad.append(f'{k[0]}-{k[1]} is {have.get(k)}, original is unconnected')
    tb2 = [have[('TB2', str(i))] for i in range(1, 11)]
    if tb2 != ['G2', 'G1', 'Y1', 'Y', 'R', 'O', 'C', 'W2', 'H1', 'H2']: bad.append(f'TB2 order {tb2}')
    return bad

# ---- rev D wiring, written out a second time independently of design.py
IC = {'U1': ['RTC1', 'CTC1', 'RS1', None, 'C', 'NO', 'C', 'NS', 'VDD', 'C', None, 'VDD', 'TESTB', 'VDD'],      # CD4541: 5 AR=0, 6 MR, 7 VSS, 8 Q, 9 QSEL=1, 10 MODE=0, 12 A=1, 13 B, 14 VDD
      'U2': ['RTC2', 'CTC2', 'RS2', None, 'C', 'OC', 'C', 'NR', 'VDD', 'C', None, 'VDD', 'TESTB', 'VDD'],
      'U3': ['NO', 'NO', 'OC', 'PQ', 'NSP', 'NPQ', 'C', 'NR', 'PQ', 'NPQ', None, 'VDD', 'VDD', 'VDD']}        # CD4093: (1,2)>3 (5,6)>4 (8,9)>10 (12,13)>11
TWO = {'R1': {'X1', 'RTC1'}, 'C2': {'X1', 'CTC1'}, 'R2': {'X1', 'RS1'}, 'R22': {'X2', 'RTC2'}, 'C13': {'X2', 'CTC2'}, 'R23': {'X2', 'RS2'},
       'R24': {'NS', 'NSP'}, 'C15': {'NSP', 'C'}, 'R25': {'PQ', 'GATE'}, 'R12': {'GATE', 'VDD'}, 'R26': {'VDD', 'NO'},
       'R10': {'OPK', 'OG'}, 'R11': {'OG', 'C'}, 'C9': {'OPK', 'C'}, 'R9': {'PDRP', 'VDD'}, 'DZ1': {'VDD', 'C'}, 'C16': {'VDD', 'C'},
       'C8': {'VDD', 'C'}, 'C10': {'VDD', 'C'}, 'C14': {'VDD', 'C'}, 'R27': {'VDD', 'TESTB'}, 'JP1': {'TESTB', 'C'}, 'R20': {'OC', 'LD8A'},
       'R3': {'PDRS', 'PDRP'}, 'C1': {'PDRP', 'C'}, 'C11': {'PDRP', 'C'}, 'C12': {'PDRP', 'C'},
       'R4': {'W2', 'DRA'}, 'R5': {'H1', 'CR2A'}, 'R6': {'G1', 'FR1A'}, 'R7': {'G2', 'FR2A'}, 'R8': {'CR1IN', 'CR1A'},
       'C3': {'DRP', 'DRN'}, 'C4': {'CR2P', 'CR2N'}, 'C5': {'FR1P', 'FR1N'}, 'C6': {'FR2P', 'FR2N'}, 'C7': {'CR1P', 'CR1N'},
       'RV1': {'L1F', 'L2F'}, 'C20': {'L2F', 'SNB'}, 'R21': {'SNB', 'PUMP'}, 'TVS1': {'R', 'C'}, 'R19': {'L7A', 'LD7A'},
       'F1': {'L2', 'L2F'}, 'F2': {'L1', 'L1F'}, 'F3': {'RIN', 'R'}}
# diodes as (anode net, cathode net)
DIODES = {'D1': ('R', 'PDRS'), 'D3': ('PDRD', 'PDRP'), 'D2': ('O', 'OPK'), 'D9': ('R', 'L7A'), 'DZ1': ('C', 'VDD')}
for n, (ac1, ac2, p, m) in {11: ('DRA', 'C', 'DRP', 'DRN'), 21: ('CR2A', 'C', 'CR2P', 'CR2N'), 31: ('FR1A', 'FRET', 'FR1P', 'FR1N'),
                             41: ('FR2A', 'FRET', 'FR2P', 'FR2N'), 51: ('CR1A', 'C', 'CR1P', 'CR1N')}.items():
    DIODES.update({f'D{n}': (m, ac1), f'D{n+1}': (ac1, p), f'D{n+2}': (ac2, p), f'D{n+3}': (m, ac2)})
Q = {('Q1', 'S'): 'C', ('Q1', 'G'): 'GATE', ('Q1', 'D'): 'PDRD', ('Q2', 'S'): 'C', ('Q2', 'G'): 'OG', ('Q2', 'D'): 'NO'}
LEDS = {'LD1': ('R13', 'DR'), 'LD2': ('R14', 'FR1'), 'LD3': ('R15', 'CR2'), 'LD4': ('R16', 'FR2'), 'LD5': ('R17', 'PDR'), 'LD6': ('R18', 'CR1')}
LINE = {('DR', '11'): 'L1F', ('DR', '12'): 'FANA', ('FR1', '11'): 'FANA', ('FR1', '12'): 'FANX', ('FR1', '14'): 'FANB',
        ('FR2', '21'): 'FANX', ('FR2', '24'): 'HI', ('FR2', '11'): 'FANB', ('FR2', '12'): 'LO', ('FR2', '14'): 'MED',
        ('PDR', '11'): 'L1F', ('PDR', '14'): 'PUMP', ('DR', '21'): 'HTR', ('DR', '22'): 'H2',
        ('CR2', '21'): 'Y', ('CR2', '24'): 'YSW', ('CR2', '11'): 'R', ('CR2', '14'): 'CR1IN',
        ('CR1', '21'): 'FRET', ('CR1', '24'): 'C', ('CR1', '11'): 'Y1', ('CR1', '14'): 'YSW'}

def comp(ref): return next(c for c in COMPS if c['ref'] == ref)
def diode_dir(ref):
    c = comp(ref); p1, p2 = have[(ref, '1')], have[(ref, '2')]
    if c['kind'] == 'dv': return (p2, p1) if c['cath'] == 'body' else (p1, p2)
    return (p2, p1) if c['band'] == 'a' else (p1, p2)

def revd_check():
    bad = []
    for u, nets in IC.items():
        for i, n in enumerate(nets):
            if have.get((u, str(i + 1)), 'missing') != n: bad.append(f'{u}.{i+1} is {have.get((u, str(i+1)))}, expected {n}')
    for ref, nets in TWO.items():
        got = {p['net'] for p in PADS if p['ref'] == ref}
        if got != nets: bad.append(f'{ref} joins {got}, expected {nets}')
    for ref, d in DIODES.items():
        if diode_dir(ref) != d: bad.append(f'{ref} points {diode_dir(ref)}, expected {d}')
    for k, n in {**Q, **LINE}.items():
        if have.get(k) != n: bad.append(f'{k} is {have.get(k)}, expected {n}')
    for led, (res, relay) in LEDS.items():
        coil_p, coil_ret = have[(relay, 'A1')], have[(relay, 'A2')]
        node = have[(led, 'K')]
        if have[(led, 'A')] != coil_p: bad.append(f'{led} anode is {have[(led, "A")]}, coil feed is {coil_p}')
        if {have[(res, '1')], have[(res, '2')]} != {coil_ret, node}: bad.append(f'{res} does not return {led} to {coil_ret}')
        if sum(1 for p in PADS if p['net'] == node) != 2: bad.append(f'{node} has stray connections')
    if (have[('LD7', 'A')], have[('LD7', 'K')]) != ('LD7A', 'C'): bad.append('LD7')
    if (have[('LD8', 'A')], have[('LD8', 'K')]) != ('LD8A', 'C'): bad.append('LD8')
    if have[('PDR', 'A1')] != 'PDRP' or have[('PDR', 'A2')] != 'PDRD': bad.append('PDR coil')
    # every part is covered by one of the tables above
    covered = set(IC) | set(TWO) | set(DIODES) | {k[0] for k in Q} | set(LEDS) | {r for r, _ in LEDS.values()} | set(RELAYS) | {'LD7', 'LD8', 'TB1', 'TB2', 'PL1', 'PL2', 'PL3', 'TP1', 'TP3', 'TP5'}
    left = sorted({c['ref'] for c in COMPS} - covered)
    if left: bad.append(f'parts not covered by the hand-written tables: {left}')
    return bad, len(IC) * 14 + len(TWO) + len(DIODES) + len(Q) + len(LINE) + len(LEDS) * 3 + 3

if __name__ == '__main__':
    bad = 0
    for name, t, kw, exp in CASES:
        got = solve(t, **kw)
        ok = all(got[k] == v for k, v in exp.items())
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {name:34s} fan={','.join(got['fan']) or '-':5s} Y1={int(got['Y1'])} pump={int(got['pump'])} heater={int(got['heater'])} 24V={int(got['lamp24'])} relays={got['relays']}")
    print(f'behaviour ({len(CASES)} cases):', 'PASS' if not bad else f'{bad} FAILED')
    # no setting of the six relays may ever put line on more than one fan lead
    worst = 0
    for bits in itertools.product([0, 1], repeat=6):
        par = {}
        def find(a):
            par.setdefault(a, a)
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for r, s in zip(RELAYS, bits):
            for k in '12':
                a, b = pin[(r, k + '1')], pin[(r, k + ('4' if s else '2'))]; par[find(a)] = find(b)
        worst = max(worst, sum(find(n) == find('L1F') for n in ('HI', 'MED', 'LO')))
    print('all 64 relay combinations: at most', worst, 'fan lead live:', 'PASS' if worst <= 1 else 'FAIL')
    pm = pinmap_check()
    for e in pm: print('BAD pin map:', e)
    print(f'connector pin map vs traced original ({len(TRACED)} pins, {len(SPARE)} spares, TB2 order, 3 fuses in path):', 'PASS' if not pm else f'{len(pm)} FAILED')
    rd, n = revd_check()
    for e in rd: print('BAD rev D wiring:', e)
    print(f'rev D wiring against hand-written tables ({n} entries, every part covered):', 'PASS' if not rd else f'{len(rd)} FAILED')
