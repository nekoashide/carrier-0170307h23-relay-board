"""Relay logic board, functional replacement for Carrier/Delchi 0170307H23.
Geometry in mm, origin top-left of the component side, y down."""

W, H = 94.5, 146.0
HOLES = [(6.5, 6.5), (53.8, 6.5), (88.0, 6.5), (6.5, 139.5), (88.0, 139.5)]
HOLE_D = 3.6

HV = {'L1', 'L2', 'FANA', 'FANX', 'FANB', 'HI', 'MED', 'LO', 'PUMP'}

PADS = []
COMPS = []


def P(ref, pin, x, y, net, drill, sx, sy=None, hv=False):
    PADS.append(dict(ref=ref, pin=str(pin), x=round(x, 3), y=round(y, 3), net=net,
                     drill=drill, sx=sx, sy=sy if sy else sx,
                     hv=bool(hv or (net in HV))))


RD, RP = 1.5, 2.4       # relay drill / pad


def relay_4052(ref, x0, yt, top, bot, coil, hv_top=False, hv_bot=False):
    """Finder 40.52. Coil pins at x0, rows yt (A2 row) and yt+7.5 (A1 row).
    top/bot = (COM, NC, NO) nets for the two poles."""
    yb = yt + 7.5
    P(ref, 'A2', x0, yt, coil[1], RD, RP)
    P(ref, 'A1', x0, yb, coil[0], RD, RP)
    for (pin, dx, net) in (('22', 15, top[1]), ('21', 20, top[0]), ('24', 25, top[2])):
        P(ref, pin, x0 + dx, yt, net, RD, RP, hv=hv_top)
    for (pin, dx, net) in (('12', 15, bot[1]), ('11', 20, bot[0]), ('14', 25, bot[2])):
        P(ref, pin, x0 + dx, yb, net, RD, RP, hv=hv_bot)
    COMPS.append(dict(ref=ref, value='Finder 40.52.9.024.0000', kind='relay',
                      rect=(x0 - 2.5, yt - 2.45, x0 + 26.5, yb + 2.45),
                      label=(x0 + 9, yt + 3.75)))


def relay_4031(ref, x0, yt, com, nc, no, coil, hv=False):
    """Finder 40.31. A2 row (yt) carries 11; A1 row carries 12 and 14."""
    yb = yt + 7.5
    P(ref, 'A2', x0, yt, coil[1], RD, RP)
    P(ref, 'A1', x0, yb, coil[0], RD, RP)
    P(ref, '11', x0 + 20, yt, com, RD, RP, hv=hv)
    P(ref, '12', x0 + 16.5, yb, nc, RD, RP, hv=hv)
    P(ref, '14', x0 + 23.5, yb, no, RD, RP, hv=hv)
    COMPS.append(dict(ref=ref, value='Finder 40.31.9.024.0000', kind='relay',
                      rect=(x0 - 2.5, yt - 2.45, x0 + 26.5, yb + 2.45),
                      label=(x0 + 9, yt + 3.75)))


def relay_5513(ref, xc, y0, poles, coil):
    """Finder 55.13. Coil row y0 (outer columns), then COM, NO, NC rows."""
    P(ref, 'A1', xc - 6.6, y0, coil[0], RD, RP)
    P(ref, 'A2', xc + 6.6, y0, coil[1], RD, RP)
    for i, (com, nc, no) in enumerate(poles):
        x = xc + (i - 1) * 6.6
        n = i + 1
        P(ref, f'{n}1', x, y0 + 6.35, com, RD, RP)
        P(ref, f'{n}4', x, y0 + 12.7, no, RD, RP)
        P(ref, f'{n}2', x, y0 + 16.8, nc, RD, RP)
    COMPS.append(dict(ref=ref, value='Finder 55.13.9.024.0000', kind='relay',
                      rect=(xc - 10.35, y0 - 6.7, xc + 10.35, y0 + 21.0),
                      label=(xc, y0 + 3.2)))


def axial(ref, value, xl, xr, y, net_l, net_r, kind='res', band=None):
    P(ref, '1', xl, y, net_l, 0.9, 2.0)
    P(ref, '2', xr, y, net_r, 0.9, 2.0)
    COMPS.append(dict(ref=ref, value=value, kind=kind, axial=(xl, xr, y), band=band,
                      label=((xl + xr) / 2, y)))


def ecap(ref, value, xp, y, pitch, dia, net_p, net_n):
    P(ref, '+', xp, y, net_p, 0.9, 2.0)
    P(ref, '-', xp + pitch, y, net_n, 0.9, 2.0)
    COMPS.append(dict(ref=ref, value=value, kind='ecap', circle=(xp + pitch / 2, y, dia / 2),
                      plus=(xp, y), label=(xp + pitch / 2, y - dia / 2 - 0.2)))


# ---------------------------------------------------------------- relays
# positions scaled from the listing photos (pin pitch used as the ruler)
relay_4052('DR', 9.0, 23.5, top=('L1', 'FANA', None), bot=('HTR', 'H2', None),
           coil=('DRP', 'C'), hv_top=True)
relay_4031('FR1', 9.0, 42.25, com='FANA', nc='FANX', no='FANB', coil=('FR1P', 'C'), hv=True)
relay_4052('CR2', 9.0, 57.0, top=('Y', None, 'YSW'), bot=('R', None, 'CR1IN'),
           coil=('CR2P', 'C'))
relay_4031('PDR', 46.5, 26.5, com='L1', nc=None, no='PUMP', coil=('PDRP', 'PDRD'), hv=True)
relay_4052('FR2', 46.5, 43.5, top=('FANX', None, 'HI'), bot=('FANB', 'LO', 'MED'),
           coil=('FR2P', 'C'), hv_top=True, hv_bot=True)
relay_5513('CR1', 65.5, 101.5,
           poles=[('YSW', None, 'Y1'), ('FR1IN', None, 'G1'), ('FR2IN', None, 'G2')],
           coil=('CR1P', 'C'))

# ---------------------------------------------------------------- connectors
for x, net in ((65.5, 'L1'), (75.5, 'L2')):
    P('TB1', net + 'a', x, 11.0, net, 1.6, 3.2)
    P('TB1', net + 'b', x, 16.0, net, 1.6, 3.2)
COMPS.append(dict(ref='TB1', value='2-pole 10 mm PCB terminal block', kind='conn',
                  rect=(60.0, 6.5, 81.0, 19.5), label=(70.5, 21.2)))

# PL1 is the transformer plug: line out on 1 and 3, 24 V back on 5 and 6 (traced on the original)
PL1 = {1: ('L1', True), 3: ('L2', True), 5: ('C', False), 6: ('R', False)}
for k, (net, hv) in PL1.items():
    P('PL1', k, 20.4 + 3.96 * (k - 1), 7.5, net, 1.7, 2.3, 3.2, hv=hv)
COMPS.append(dict(ref='PL1', value='3.96 mm header, 6 way (2,4 omitted)', kind='conn',
                  rect=(17.9, 4.0, 42.7, 11.0), label=(30.3, 12.6)))

PL3 = {1: ('L2', True), 2: ('L2', True), 4: ('PUMP', True), 5: (None, True), 6: ('L1', True),
       7: ('HI', True), 8: ('MED', True), 9: ('LO', True)}
for k, (net, hv) in PL3.items():
    P('PL3', k, 89.3, 28.5 + 3.96 * (k - 1), net, 1.7, 3.2, 2.3, hv=hv)
COMPS.append(dict(ref='PL3', value='3.96 mm header, 10 way (3,10 omitted)', kind='conn',
                  rect=(85.8, 26.0, 92.8, 66.6), label=(82.3, 25.0)))

PL2 = {1: 'C', 2: 'CR1IN', 3: 'R', 4: 'Y', 5: 'YSW', 6: None, 8: 'HTR', 9: None, 10: 'C'}
for k, net in PL2.items():
    P('PL2', k, 89.3, 83.1 + 3.96 * (k - 1), net, 1.7, 3.2, 2.3)
COMPS.append(dict(ref='PL2', value='3.96 mm header, 10 way (7 omitted)', kind='conn',
                  rect=(85.8, 80.6, 92.8, 121.2), label=(82.3, 79.6)))

TB2 = ['G2', 'G1', 'Y1', 'Y', 'R', 'O', 'C', 'W2', 'H1', 'H2']      # pin 1..10
for i, net in enumerate(TB2):
    P('TB2', i + 1, 69.5 - 5.0 * i, 141.0, net, 1.3, 2.6)
COMPS.append(dict(ref='TB2', value='10-pole 5.0 mm screw terminal', kind='conn',
                  rect=(21.9, 136.6, 72.1, 145.2), label=(77.0, 141.6)))

# ---------------------------------------------------------------- coil drivers
RC = '56R 1W'
rows = [('D4', 'R4', 'W2', 'DRM', 'DRP'), ('D5', 'R5', 'H1', 'CR2M', 'CR2P'),
        ('D6', 'R6', 'FR1IN', 'FR1M', 'FR1P'), ('D7', 'R7', 'FR2IN', 'FR2M', 'FR2P')]
for i, (d, r, nin, nm, np_) in enumerate(rows):
    y = 72.0 + 8.0 * i
    axial(d, '1N4007', 7.5, 17.5, y, nm, nin, kind='diode', band='l')
    axial(r, RC, 7.5, 17.5, y + 4.0, nm, np_)
ecap('C3', '100uF 63V', 25.5, 74.0, 3.5, 8.0, 'DRP', 'C')
ecap('C4', '100uF 63V', 38.0, 74.0, 3.5, 8.0, 'CR2P', 'C')
ecap('C5', '100uF 63V', 25.5, 86.0, 3.5, 8.0, 'FR1P', 'C')
ecap('C6', '100uF 63V', 38.0, 86.0, 3.5, 8.0, 'FR2P', 'C')

ecap('C7', '220uF 63V', 57.0, 79.0, 5.0, 10.0, 'CR1P', 'C')
axial('D8', '1N4007', 55.0, 65.0, 87.0, 'CR1IN', 'CR1M', kind='diode', band='r')
axial('R8', RC, 55.0, 65.0, 91.0, 'CR1P', 'CR1M')

# ---------------------------------------------------------------- pump delay timer
for i, (pin, net) in enumerate((('S', 'C'), ('G', 'GATE'), ('D', 'PDRD'))):
    P('Q1', pin, 26.0 + 2.5 * i, 98.0, net, 0.8, 1.6)
COMPS.append(dict(ref='Q1', value='2N7000', kind='to92', rect=(24.6, 96.3, 32.4, 99.7),
                  label=(35.2, 98.0)))
ecap('C2', '1000uF 25V', 11.5, 110.0, 5.0, 10.0, 'GATE', 'C')
ecap('C1', '220uF 63V', 11.5, 125.0, 5.0, 10.0, 'PDRP', 'C')
axial('D1', '1N4007', 26.0, 36.0, 105.0, 'R', 'PDRS', kind='diode', band='r')
axial('R3', RC, 26.0, 36.0, 109.0, 'PDRP', 'PDRS')
axial('D3', '1N4007', 26.0, 36.0, 113.0, 'PDRP', 'PDRD', kind='diode', band='l')
axial('R2', '91k', 26.0, 36.0, 117.0, 'GATE', 'C')
axial('R1', '110k', 26.0, 36.0, 121.0, 'GATE', 'TMR')
axial('D2', '1N4007', 26.0, 36.0, 125.0, 'O', 'TMR', kind='diode', band='r')


def netname(p):
    return p['net'] or f"~{p['ref']}.{p['pin']}"


NC_HV = {netname(p) for p in PADS if p['net'] is None and p['hv']}


def is_hv(n):
    return n in HV or n in NC_HV


def clr(a, b):
    """copper-to-copper clearance rule between two nets, mm"""
    if a == b:
        return 0.0
    ha, hb = is_hv(a), is_hv(b)
    if ha and hb:
        return 3.2 if 'L2' in (a, b) else 1.5
    if ha != hb:
        return 3.2
    return 0.5


def width(n):
    if n in ('FANX', 'FANB'):
        return 1.0
    return 1.6 if n in HV else 0.8


VIA_D, VIA_DRILL = 1.3, 0.6
EDGE_CLR = 1.0
HOLE_KEEP = HOLE_D / 2 + 1.5

# Two line-voltage links are placed by hand: they share the one gap between the
# CR2 contacts and the FR2 coil, which a 0.5 mm routing grid cannot split.
PREROUTE = {
    'FANX': [[(25.5, 49.75), (29.25, 46.0), (36.0, 46.0), (41.6, 53.3), (44.0, 58.5), (50.5, 58.5),
              (52.5, 56.5), (52.5, 40.75), (54.5, 38.75), (66.5, 38.75), (66.5, 43.5)]],
    'FANB': [[(32.5, 49.75), (35.5, 49.75), (39.0, 54.6), (42.0, 61.25), (53.5, 61.25), (55.5, 59.25),
              (55.5, 49.25), (57.5, 47.25), (66.5, 47.25), (66.5, 51.0)]],
}

# One L1 link is hand-placed on the component side. PL3 pin 6 (L1) sits between the pump pin and the
# fan pins, so on a single layer it would have to cross the pump trace. The original board solves the
# same crossing by putting one of the two on the component side.
PRESEED = {
    'L1': [dict(layer='F', w=1.6, pads=[('PL3', '6')],
                pts=[(66.5, 26.5), (74.5, 26.5), (74.5, 38.0), (84.8, 48.3), (89.3, 48.3)])],
}

NETS = {}
for p in PADS:
    if p['net']:
        NETS.setdefault(p['net'], []).append(p)

if __name__ == '__main__':
    print(len(PADS), 'pads', len(NETS), 'nets', len(COMPS), 'components')
    for n, ps in sorted(NETS.items()):
        print(f"{n:6s}", ' '.join(f"{p['ref']}.{p['pin']}" for p in ps))
    singles = [n for n, ps in NETS.items() if len(ps) < 2]
    print('single-pad nets:', singles)
