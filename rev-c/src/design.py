"""Fan-coil relay board, rev B: cost-reduced version of the functional replacement for
Carrier/Delchi 0170307H23. Same outline, mounting holes and harness connectors as rev A.
Geometry in mm, origin top-left of the component side, y down."""

REV = 'B'
W, H = 94.5, 146.0
HOLES = [(6.5, 6.5), (53.8, 6.5), (88.0, 6.5), (6.5, 139.5), (88.0, 139.5)]
HOLE_D = 3.6
# unused centre pin of the 3-pole line terminal: drilled, no copper
PINHOLES = [(70.5, 13.5, 1.4)]

HV = {'L1', 'L2', 'L2F', 'FANA', 'FANX', 'FANB', 'HI', 'MED', 'LO', 'PUMP'}
OTHER_LEG = ('L2', 'L2F')      # the second line conductor, before and after the fuse

PADS = []
COMPS = []


def P(ref, pin, x, y, net, drill, sx, sy=None, hv=False):
    PADS.append(dict(ref=ref, pin=str(pin), x=round(x, 3), y=round(y, 3), net=net,
                     drill=drill, sx=sx, sy=sy if sy else sx,
                     hv=bool(hv or (net in HV))))


RELAY = 'TE Schrack RTE24024'
RD, RP = 1.4, 2.4       # relay drill (datasheet hole 1.3 +0.1) / pad


def relay_rt2(ref, x0, yt, top, bot, coil, hv_top=False, hv_bot=False):
    """TE RT2 (RT424024), datasheet drawing S0418-CA. Coil pins at x0, rows 7.5 mm apart.
    Contact columns at 15.26 / 20.3 / 25.34 mm from the coil pins: NC, COM, NO.
    top = A2 row pole (22, 21, 24), bot = A1 row pole (12, 11, 14); each (COM, NC, NO)."""
    yb = yt + 7.5
    P(ref, 'A2', x0, yt, coil[1], RD, RP)
    P(ref, 'A1', x0, yb, coil[0], RD, RP)
    for (pin, dx, net) in (('22', 15.26, top[1]), ('21', 20.3, top[0]), ('24', 25.34, top[2])):
        P(ref, pin, x0 + dx, yt, net, RD, RP, hv=hv_top)
    for (pin, dx, net) in (('12', 15.26, bot[1]), ('11', 20.3, bot[0]), ('14', 25.34, bot[2])):
        P(ref, pin, x0 + dx, yb, net, RD, RP, hv=hv_bot)
    COMPS.append(dict(ref=ref, value=RELAY, kind='relay',
                      rect=(x0 - 2.35, yt - 2.6, x0 + 26.65, yb + 2.6),
                      label=(x0 + 8.8, yt + 3.75)))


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


# ---------------------------------------------------------------- relays (six of one type)
XL, XR = 8.7, 46.2          # coil-pin columns; puts the contact columns on the routing grid
relay_rt2('DR', XL, 23.5, top=('L1', 'FANA', None), bot=('HTR', 'H2', None),
          coil=('DRP', 'C'), hv_top=True)
relay_rt2('FR1', XL, 42.5, top=('FANA', 'FANX', 'FANB'), bot=(None, None, None),
          coil=('FR1P', 'FRET'), hv_top=True, hv_bot=True)
relay_rt2('CR2', XL, 57.0, top=('Y', None, 'YSW'), bot=('R', None, 'CR1IN'),
          coil=('CR2P', 'C'))
relay_rt2('PDR', XR, 26.5, top=('L1', None, 'PUMP'), bot=(None, None, None),
          coil=('PDRP', 'PDRD'), hv_top=True, hv_bot=True)
relay_rt2('FR2', XR, 43.5, top=('FANX', None, 'HI'), bot=('FANB', 'LO', 'MED'),
          coil=('FR2P', 'FRET'), hv_top=True, hv_bot=True)
# CR1 is now 2-pole: one contact in the shared return of both fan-relay coils (FRET),
# one in the Y1 line. Rev A used a 3-pole relay with a contact in each fan-relay feed.
relay_rt2('CR1', 51.7, 103.0, top=('FRET', None, 'C'), bot=('Y1', None, 'YSW'),
          coil=('CR1P', 'C'))

# ---------------------------------------------------------------- connectors
P('TB1', 'L1', 65.5, 13.5, 'L1', 1.3, 2.6)
P('TB1', 'L2', 75.5, 13.5, 'L2', 1.3, 2.6)
COMPS.append(dict(ref='TB1', value='Phoenix Contact 1935174 (3-pole 5.0 mm, centre unused)', kind='conn',
                  rect=(62.9, 9.3, 78.1, 18.3), label=(57.2, 16.6)))

# PL1 is the transformer plug: line out on 1 and 3, 24 V back on 5 and 6 (traced on the original)
PL1 = {1: ('L1', True), 3: ('L2', True), 5: ('C', False), 6: ('R', False)}
for k, (net, hv) in PL1.items():
    P('PL1', k, 20.4 + 3.96 * (k - 1), 7.5, net, 1.7, 2.3, 3.2, hv=hv)
COMPS.append(dict(ref='PL1', value='Molex 26-60-4060 (pins 2,4 pulled)', kind='conn',
                  rect=(17.9, 4.0, 42.7, 11.0), label=(30.3, 12.6)))

PL3 = {1: ('L2F', True), 2: ('L2F', True), 4: ('PUMP', True), 5: (None, True), 6: ('L1', True),
       7: ('HI', True), 8: ('MED', True), 9: ('LO', True)}
for k, (net, hv) in PL3.items():
    P('PL3', k, 89.3, 28.5 + 3.96 * (k - 1), net, 1.7, 3.2, 2.3, hv=hv)
COMPS.append(dict(ref='PL3', value='Molex 26-60-4100 (pins 3,10 pulled)', kind='conn',
                  rect=(85.8, 26.0, 92.8, 66.6), label=(82.6, 68.3)))

PL2 = {1: 'C', 2: 'CR1IN', 3: 'R', 4: 'Y', 5: 'YSW', 6: None, 8: 'HTR', 9: None, 10: 'C'}
for k, net in PL2.items():
    P('PL2', k, 89.3, 83.1 + 3.96 * (k - 1), net, 1.7, 3.2, 2.3)
COMPS.append(dict(ref='PL2', value='Molex 26-60-4100 (pin 7 pulled)', kind='conn',
                  rect=(85.8, 80.6, 92.8, 121.2), label=(82.3, 79.6)))

TB2 = ['G2', 'G1', 'Y1', 'Y', 'R', 'O', 'C', 'W2', 'H1', 'H2']      # pin 1..10
for i, net in enumerate(TB2):
    P('TB2', i + 1, 69.5 - 5.0 * i, 141.0, net, 1.3, 2.6)
COMPS.append(dict(ref='TB2', value='Phoenix Contact 1935242 (10-pole 5.0 mm)', kind='conn',
                  rect=(21.9, 136.6, 72.1, 145.2), label=(77.0, 141.6)))

# ---------------------------------------------------------------- coil drivers (all six identical)
RC = '110R 1W'
CC = '100uF 63V 105C'
rows = [('D4', 'R4', 'W2', 'DRM', 'DRP'), ('D5', 'R5', 'H1', 'CR2M', 'CR2P'),
        ('D6', 'R6', 'G1', 'FR1M', 'FR1P'), ('D7', 'R7', 'G2', 'FR2M', 'FR2P')]
for i, (d, r, nin, nm, np_) in enumerate(rows):
    y = 72.0 + 8.0 * i
    axial(d, '1N4007', 7.5, 17.5, y, nm, nin, kind='diode', band='l')
    axial(r, RC, 7.5, 17.5, y + 4.0, nm, np_)
ecap('C3', CC, 24.5, 74.0, 5.0, 10.0, 'DRP', 'C')
ecap('C4', CC, 37.0, 74.0, 5.0, 10.0, 'CR2P', 'C')
ecap('C5', CC, 24.5, 86.0, 5.0, 10.0, 'FR1P', 'FRET')
ecap('C6', CC, 37.0, 86.0, 5.0, 10.0, 'FR2P', 'FRET')

ecap('C7', CC, 57.0, 79.0, 5.0, 10.0, 'CR1P', 'C')
axial('D8', '1N4007', 55.0, 65.0, 87.0, 'CR1IN', 'CR1M', kind='diode', band='r')
axial('R8', RC, 55.0, 65.0, 91.0, 'CR1P', 'CR1M')

# ---------------------------------------------------------------- pump delay timer (rev C)
# A CMOS 555 used as a threshold switch. Node TMN sits high when idle (R1 to VCC). An O call turns Q2 on,
# which pulls TMN down through R2; below 1/3 VCC the output goes high and Q1 pulls the pump relay in.
# When the call ends R1 recharges C2; above 2/3 VCC the output goes low. The relay snaps both ways.
def to92(ref, x, y, nets, value='2N7000'):
    for i, (pin, net) in enumerate(zip('SGD', nets)):
        P(ref, pin, x + 2.5 * i, y, net, 0.8, 1.6)
    COMPS.append(dict(ref=ref, value=value, kind='to92', rect=(x - 1.4, y - 1.7, x + 6.4, y + 1.7),
                      label=(x + 9.2, y), sgd=(x, y - 2.8)))


def ccap(ref, value, x, y, net_a, net_b):
    P(ref, '1', x, y, net_a, 0.8, 1.8)
    P(ref, '2', x + 5.0, y, net_b, 0.8, 1.8)
    COMPS.append(dict(ref=ref, value=value, kind='ccap', rect=(x - 1.3, y - 1.4, x + 6.3, y + 1.4), label=(x + 2.5, y)))


def dip8(ref, value, x, y, nets):
    for i in range(4):
        P(ref, str(i + 1), x, y + 2.54 * i, nets[i], 0.8, 1.6)
        P(ref, str(8 - i), x + 7.62, y + 2.54 * i, nets[7 - i], 0.8, 1.6)
    COMPS.append(dict(ref=ref, value=value, kind='dip8', rect=(x + 0.6, y - 1.3, x + 7.02, y + 8.92), label=(x + 3.81, y + 3.81)))


def led_unit(led, res, x, y0, ret, pnet):
    """Indicator across one relay coil: stand-up resistor (5 mm) above a 3 mm LED, all on one line."""
    node = led + 'K'
    P(res, '1', x, y0, ret, 0.9, 2.0)
    P(res, '2', x, y0 + 5.0, node, 0.9, 2.0)
    P(led, 'K', x, y0 + 7.5, node, 0.9, 1.8)
    P(led, 'A', x, y0 + 10.04, pnet, 0.9, 1.8)
    COMPS.append(dict(ref=res, value='10k', kind='resv', line=(x, y0, x, y0 + 5.0), label=(x + 2.1, y0 + 2.5)))
    COMPS.append(dict(ref=led, value='LED red 3 mm 2 mA', kind='led', circle=(x, y0 + 8.77, 1.9), label=(x + 3.2, y0 + 8.77)))


to92('Q1', 26.0, 98.0, ('C', 'GATE', 'PDRD'))
ecap('C2', '1000uF 25V 105C', 11.5, 110.0, 5.0, 10.0, 'TMN', 'C')
ecap('C1', CC, 11.5, 125.0, 5.0, 10.0, 'PDRP', 'C')
axial('D1', '1N4007', 26.0, 36.0, 105.0, 'R', 'PDRS', kind='diode', band='r')
axial('R3', RC, 26.0, 36.0, 109.0, 'PDRP', 'PDRS')
axial('D3', '1N4007', 26.0, 36.0, 113.0, 'PDRP', 'PDRD', kind='diode', band='l')
axial('R2', '22k', 26.0, 36.0, 117.0, 'TMN', 'RON')
axial('R1', '110k', 26.0, 36.0, 121.0, 'TMN', 'VCC')
axial('D2', '1N4007', 26.0, 36.0, 125.0, 'O', 'OPK', kind='diode', band='r')
to92('Q2', 40.0, 117.0, ('C', 'OG', 'RON'))
ccap('C9', '1uF 50V X7R', 40.0, 125.0, 'OPK', 'C')
dip8('U1', 'TLC555CP', 52.0, 118.0, ('C', 'TMN', 'GATE', 'VCC', 'CONT', 'TMN', None, 'VCC'))
ccap('C8', '100nF 50V X7R', 48.0, 130.0, 'VCC', 'C')
ccap('C10', '100nF 50V X7R', 56.5, 130.0, 'CONT', 'C')
axial('R9', '10k', 64.0, 74.0, 117.0, 'PDRP', 'VCC')
axial('DZ1', '12V zener 0.5W', 64.0, 74.0, 121.0, 'VCC', 'C', kind='diode', band='l')
axial('R10', '100k', 64.0, 74.0, 125.0, 'OPK', 'OG')
axial('R11', '47k', 64.0, 74.0, 129.0, 'OG', 'C')
axial('R12', '100k', 64.0, 74.0, 133.0, 'GATE', 'C')

# ---------------------------------------------------------------- protection (rev C)
# Fuse in the L2 return of the fan and pump. The transformer feed (PL1) and the L1 pass-through (PL3-6)
# stay unfused, as on the original, because what the unit hangs on them is not known.
P('F1', '1', 81.5, 3.3, 'L2', 1.1, 2.4, hv=True)
P('F1', '2', 81.5, 28.7, 'L2F', 1.1, 2.4, hv=True)
COMPS.append(dict(ref='F1', value='Fuse 5x20 mm T4A 250V ceramic, axial leads', kind='box',
                  rect=(78.9, 5.6, 84.1, 26.4), label=(81.5, 16.0), rot=90, text='F1 T4A 250V'))
# RV1 sits across L1 and the fused side of L2, so a varistor that fails short blows F1.
P('RV1', '1', 88.5, 13.5, 'L1', 1.0, 2.2, hv=True)
P('RV1', '2', 88.5, 21.0, 'L2F', 1.0, 2.2, hv=True)
COMPS.append(dict(ref='RV1', value='Varistor 300 VAC 10 mm', kind='box',
                  rect=(85.7, 11.1, 91.3, 23.4), label=(88.5, 17.25), rot=90, text='RV1'))
P('RV2', '1', 82.0, 40.4, 'PUMP', 1.0, 2.2, hv=True)
P('RV2', '2', 82.0, 47.9, 'L1', 1.0, 2.2, hv=True)
COMPS.append(dict(ref='RV2', value='Varistor 300 VAC 10 mm', kind='box',
                  rect=(79.2, 37.9, 84.8, 50.4), label=(82.0, 44.15), rot=90, text='RV2'))

# ---------------------------------------------------------------- relay indicators (rev C)
led_unit('LD1', 'R13', 4.0, 22.0, 'C', 'DRP')         # DR
led_unit('LD2', 'R14', 4.0, 41.0, 'FRET', 'FR1P')     # FR1
led_unit('LD3', 'R15', 4.0, 55.5, 'C', 'CR2P')        # CR2
led_unit('LD4', 'R16', 47.0, 80.0, 'FRET', 'FR2P')    # FR2
led_unit('LD5', 'R17', 41.0, 101.5, 'PDRD', 'PDRP')   # PDR (pump)
led_unit('LD6', 'R18', 47.0, 101.5, 'C', 'CR1P')      # CR1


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
        return 1.5 if (a in OTHER_LEG) == (b in OTHER_LEG) else 3.2
    if ha != hb:
        return 3.2
    return 0.5


def width(n):
    """1 oz copper. L1 and L2 are 2.0 mm, the switched fan and pump lines 1.6 mm, and the
    two links that share the CR2 / FR2 gap 1.0 mm."""
    if n in ('FANX', 'FANB'):
        return 1.0
    if n in ('FANA', 'HI', 'MED', 'LO', 'PUMP'):
        return 1.6          # these land on 3.96 mm header pins or relay-pin lanes
    return 2.0 if n in HV else 0.8


VIA_D, VIA_DRILL = 1.3, 0.6
EDGE_CLR = 1.0
HOLE_KEEP = HOLE_D / 2 + 1.5
PIN_KEEP = 3.0              # copper to the edge of the unplated pin hole: same 3.0 mm the TB1 pads keep

# Three line-voltage links are placed by hand: they thread lanes between relay pins and the
# one gap between the CR2 contacts and the FR2 coil, which a 0.5 mm routing grid cannot split.
PREROUTE = {
    'FANA': [[(23.96, 23.5), (18.3, 23.5), (16.3, 25.5), (16.3, 44.25), (18.3, 46.25), (27.0, 46.25),
              (29.0, 44.25), (29.0, 42.5)]],
    'FANX': [[(23.96, 42.5), (23.96, 40.0), (25.96, 38.0), (38.0, 38.0), (41.1, 41.1), (41.1, 52.7),
              (44.0, 58.5), (50.5, 58.5), (52.5, 56.5), (52.5, 40.75), (54.5, 38.75), (66.5, 38.75),
              (66.5, 43.5)]],
    'FANB': [[(34.04, 42.5), (36.5, 42.5), (38.5, 44.5), (38.5, 54.2), (42.0, 61.25), (53.5, 61.25),
              (55.5, 59.25), (55.5, 49.25), (57.5, 47.25), (66.5, 47.25), (66.5, 51.0)]],
}

# Two L1 links are hand-placed on the component side (the second reaches varistor RV1 past TB1 and the fuse).
# One L1 link is hand-placed on the component side. PL3 pin 6 (L1) sits between the pump pin and the
# fan pins, so on a single layer it would have to cross the pump trace. The original board solves the
# same crossing by putting one of the two on the component side. The 1.6 mm width fits the 3.96 mm pin pitch.
PRESEED = {
    'L1': [dict(layer='F', w=1.6, pads=[('PL3', '6'), ('RV2', '2')],
                pts=[(66.5, 26.5), (68.75, 30.25), (75.25, 30.25), (75.25, 41.0), (82.0, 47.75), (82.0, 48.3), (89.3, 48.3)]),
           dict(layer='F', w=1.6, pads=[('RV1', '1')],
                pts=[(65.5, 13.5), (65.5, 19.0), (82.0, 19.0), (88.5, 13.5)])],
}

NETS = {}
for p in PADS:
    if p['net']:
        NETS.setdefault(p['net'], []).append(p)

if __name__ == '__main__':
    print(len(PADS), 'pads', len(NETS), 'nets', len(COMPS), 'components')
    for n, ps in sorted(NETS.items()):
        print(f"{n:6s}", ' '.join(f"{p['ref']}.{p['pin']}" for p in ps))
    print('single-pad nets:', [n for n, ps in NETS.items() if len(ps) < 2])
