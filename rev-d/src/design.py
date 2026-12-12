"""Fan-coil relay board, rev D: the "outlast everything else" version of the functional replacement for
Carrier/Delchi 0170307H23. Same outline, mounting holes and harness connectors as revs A-C.
Geometry in mm, origin top-left of the component side, y down."""

REV = 'D'
W, H = 94.5, 146.0
HOLES = [(6.5, 6.5), (53.8, 6.5), (88.0, 6.5), (6.5, 139.5), (88.0, 139.5)]
HOLE_D = 3.6
PINHOLES = [(70.5, 13.5, 1.4)]          # unused centre pin of the 3-pole line terminal: drilled, no copper
# routed slots (x0, y0, x1, y1, width): air gaps between line and 24 V pins that sit close together
SLOTS = [(16.25, 36.5, 16.25, 50.6, 1.5),      # between the two poles of DR (one switches line, one 24 V)
         (32.28, 4.6, 32.28, 10.4, 1.5)]       # PL1, where pin 4 is pulled, between L2 and the 24 V pins

HV = {'L1', 'L2', 'L1F', 'L2F', 'FANA', 'FANX', 'FANB', 'HI', 'MED', 'LO', 'PUMP', 'SNB'}
OTHER_LEG = ('L2', 'L2F')      # the second line conductor, before and after its fuse

PADS = []
COMPS = []


def P(ref, pin, x, y, net, drill, sx, sy=None, hv=False):
    PADS.append(dict(ref=ref, pin=str(pin), x=round(x, 3), y=round(y, 3), net=net,
                     drill=drill, sx=sx, sy=sy if sy else sx,
                     hv=bool(hv or (net in HV))))


RD, RP = 1.4, 2.4       # relay drill (datasheet hole 1.3 +0.1) / pad
R_PWR = 'TE Schrack RTD14024'      # 1 pole 16 A, sealed
R_2P = 'TE Schrack RTE24024'       # 2 pole 8 A, sealed
R_AU = 'TE Schrack RTE25024'       # 2 pole 8 A, sealed, gold-plated contacts


def relay_h(ref, value, x0, yt, top, bot, coil):
    """TE RT2 footprint (datasheet drawing S0418-CA), coil end to the left. Coil pins at x0, rows 7.5 mm apart,
    contact columns 15.26 / 20.3 / 25.34 mm from the coil pins: NC, COM, NO.
    top = A2-row pole (21, 22, 24), bot = A1-row pole (11, 12, 14); each given as (COM, NC, NO)."""
    yb = yt + 7.5
    P(ref, 'A2', x0, yt, coil[1], RD, RP)
    P(ref, 'A1', x0, yb, coil[0], RD, RP)
    for (pin, dx, net) in (('22', 15.26, top[1]), ('21', 20.3, top[0]), ('24', 25.34, top[2])):
        P(ref, pin, x0 + dx, yt, net, RD, RP)
    for (pin, dx, net) in (('12', 15.26, bot[1]), ('11', 20.3, bot[0]), ('14', 25.34, bot[2])):
        P(ref, pin, x0 + dx, yb, net, RD, RP)
    COMPS.append(dict(ref=ref, value=value, kind='relay', rect=(x0 - 2.35, yt - 2.6, x0 + 26.65, yb + 2.6),
                      label=(x0 + 8.8, yt + 3.75), rot=0))


def relay_v(ref, value, xl, y0, left, right, coil, hv_left=False, hv_right=False):
    """Same footprint turned a quarter turn: coil end down, contacts up. Left column = A2-row pole (21, 22, 24),
    right column = A1-row pole (11, 12, 14); each given as (COM, NC, NO). Coil pins at y0."""
    xr = xl + 7.5
    P(ref, 'A2', xl, y0, coil[1], RD, RP)
    P(ref, 'A1', xr, y0, coil[0], RD, RP)
    for (pin, dy, net) in (('22', 15.26, left[1]), ('21', 20.3, left[0]), ('24', 25.34, left[2])):
        P(ref, pin, xl, y0 - dy, net, RD, RP, hv=hv_left)
    for (pin, dy, net) in (('12', 15.26, right[1]), ('11', 20.3, right[0]), ('14', 25.34, right[2])):
        P(ref, pin, xr, y0 - dy, net, RD, RP, hv=hv_right)
    COMPS.append(dict(ref=ref, value=value, kind='relay', rect=(xl - 2.6, y0 - 26.65, xr + 2.6, y0 + 2.35),
                      label=(xl + 3.75, y0 - 8.8), rot=90))


def flat(ref, value, xa, ya, xb, yb, net_a, net_b, kind='res', band=None, drill=0.9, pad=2.0):
    """axial part lying on the board; band = 'a' or 'b' marks the cathode end of a diode"""
    P(ref, '1', xa, ya, net_a, drill, pad)
    P(ref, '2', xb, yb, net_b, drill, pad)
    COMPS.append(dict(ref=ref, value=value, kind=kind, ends=(xa, ya, xb, yb), band=band,
                      label=((xa + xb) / 2, (ya + yb) / 2)))


def stand(ref, value, x, y, dx, dy, net_body, net_lead, kind='resv', cath=None, lab=None):
    """axial part standing on end: body over the first pad, lead folded over to the second (5 mm away).
    cath = 'body' or 'lead' for diodes"""
    P(ref, '1', x, y, net_body, 0.9, 1.8)
    P(ref, '2', x + dx, y + dy, net_lead, 0.9, 1.8)
    COMPS.append(dict(ref=ref, value=value, kind=kind, line=(x, y, x + dx, y + dy), cath=cath,
                      label=lab or (x + 1.6, y)))


def fcap(ref, value, xa, ya, xb, yb, net_a, net_b, thick=8.5, length=7.2):
    """box film capacitor, 5 mm pitch"""
    P(ref, '1', xa, ya, net_a, 0.9, 1.8)
    P(ref, '2', xb, yb, net_b, 0.9, 1.8)
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    if abs(ya - yb) < 1e-6: rect = (cx - length / 2, cy - thick / 2, cx + length / 2, cy + thick / 2)
    else: rect = (cx - thick / 2, cy - length / 2, cx + thick / 2, cy + length / 2)
    COMPS.append(dict(ref=ref, value=value, kind='fcap', rect=rect, label=(cx, cy)))


def ccap(ref, value, xa, ya, xb, yb, net_a, net_b):
    P(ref, '1', xa, ya, net_a, 0.8, 1.8)
    P(ref, '2', xb, yb, net_b, 0.8, 1.8)
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    rect = (cx - 3.8, cy - 1.4, cx + 3.8, cy + 1.4) if abs(ya - yb) < 1e-6 else (cx - 1.4, cy - 3.8, cx + 1.4, cy + 3.8)
    COMPS.append(dict(ref=ref, value=value, kind='ccap', rect=rect, label=(cx, cy)))


def to92(ref, x, y, nets, value='2N7000'):
    for i, (pin, net) in enumerate(zip('SGD', nets)):
        P(ref, pin, x + 2.5 * i, y, net, 0.8, 1.6)
    COMPS.append(dict(ref=ref, value=value, kind='to92', rect=(x - 1.4, y - 1.7, x + 6.4, y + 1.7),
                      label=(x + 2.5, y + 2.7), sgd=(x, y - 2.6)))


def dip14(ref, value, x, y, nets, mark, rot=0):
    """rot 0: pins 1-7 down the left column at x, pins 14-8 down the right column at x + 7.62.
    rot 180: pin 1 bottom right, pins 1-7 up the right column, pins 8-14 down the left column."""
    for i in range(7):
        if rot == 0:
            P(ref, str(i + 1), x, y + 2.54 * i, nets[i], 0.8, 1.6)
            P(ref, str(14 - i), x + 7.62, y + 2.54 * i, nets[13 - i], 0.8, 1.6)
        else:
            P(ref, str(i + 1), x + 7.62, y + 15.24 - 2.54 * i, nets[i], 0.8, 1.6)
            P(ref, str(14 - i), x, y + 15.24 - 2.54 * i, nets[13 - i], 0.8, 1.6)
    COMPS.append(dict(ref=ref, value=value, kind='dip14', rect=(x + 0.6, y - 2.0, x + 7.02, y + 17.24),
                      label=(x + 3.81, y + 7.62), mark=mark, rot=rot))


def led(ref, value, xk, y, xa, net_k, net_a, lab=None):
    P(ref, 'K', xk, y, net_k, 0.9, 1.8)
    P(ref, 'A', xa, y, net_a, 0.9, 1.8)
    COMPS.append(dict(ref=ref, value=value, kind='led', circle=((xk + xa) / 2, y, 1.9), label=lab or ((xk + xa) / 2, y - 2.9)))


def tp(ref, x, y, net, text):
    P(ref, '1', x, y, net, 1.0, 2.0)
    COMPS.append(dict(ref=ref, value='Test point, 1.0 mm hole (optional loop Keystone 5001)', kind='tp', circle=(x, y, 1.3), label=(x, y), text=text))


LEDV = 'LED red 3 mm 2 mA'
DIO = '1N4007'
CF = '10uF 50V film'


def coil_block(n, relay, ox, oy, ac1, ac2, p, m, led_ref, res_ref, cap_ref, led_ret=None):
    """Full-wave coil supply under a relay: indicator row, film capacitor, four diodes standing on end.
    n = first diode number. Bridge: Da m->ac1, Db ac1->p, Dc ac2->p, Dd m->ac2."""
    node = led_ref + 'K'
    stand(res_ref, '10k', ox, oy, 5.0, 0, led_ret or m, node, lab=(ox + 2.5, oy - 2.0))
    led(led_ref, LEDV, ox + 7.5, oy, ox + 10.04, node, p)
    fcap(cap_ref, CF, ox + 2.75, oy + 6.5, ox + 7.75, oy + 6.5, m, p)
    yt, yb = oy + 12.5, oy + 17.5
    stand(f'D{n}', DIO, ox, yt, 0, 5.0, m, ac1, kind='dv', cath='lead')
    stand(f'D{n+1}', DIO, ox + 3.5, yt, 0, 5.0, p, ac1, kind='dv', cath='body')
    stand(f'D{n+2}', DIO, ox + 7.0, yt, 0, 5.0, p, ac2, kind='dv', cath='body')
    stand(f'D{n+3}', DIO, ox + 10.5, yt, 0, 5.0, m, ac2, kind='dv', cath='lead')


# ================================================================ line-voltage side
YL, YR = 63.84, 69.34       # coil-pin rows of the left pair and the right pair of line relays
# DR: left column is its 24 V pole (aux-heat interlock), right column switches the fan feed.
# The spare NO pin of each pole is tied to its COM pin: electrically idle, and it lets the trace run straight through.
relay_v('DR', R_AU, 12.5, YL, left=('HTR', 'H2', 'HTR'), right=('L1F', 'FANA', 'L1F'), coil=('DRP', 'DRN'), hv_right=True)
relay_v('FR1', R_PWR, 27.0, YL, left=('FANA', 'FANX', 'FANB'), right=('FANA', 'FANX', 'FANB'), coil=('FR1P', 'FR1N'),
        hv_left=True, hv_right=True)
relay_v('FR2', R_2P, 50.0, YR, left=('FANX', None, 'HI'), right=('FANB', 'LO', 'MED'), coil=('FR2P', 'FR2N'),
        hv_left=True, hv_right=True)
relay_v('PDR', R_PWR, 64.5, YR, left=('L1F', None, 'PUMP'), right=('L1F', None, 'PUMP'), coil=('PDRP', 'PDRD'),
        hv_left=True, hv_right=True)

P('TB1', 'L1', 65.5, 13.5, 'L1', 1.3, 2.6)
P('TB1', 'L2', 75.5, 13.5, 'L2', 1.3, 2.6)
COMPS.append(dict(ref='TB1', value='Phoenix Contact 1935174 (3-pole 5.0 mm, centre unused)', kind='conn',
                  rect=(62.9, 9.3, 78.1, 18.3), label=(70.5, 16.6)))

# PL1 is the transformer plug: line out on 1 and 3 (now behind both fuses), 24 V back on 5 and 6
PL1 = {1: 'L1F', 3: 'L2F', 5: 'C', 6: 'RIN'}
for k, net in PL1.items():
    P('PL1', k, 20.4 + 3.96 * (k - 1), 7.5, net, 1.7, 2.3, 3.2)
COMPS.append(dict(ref='PL1', value='Molex 26-60-4060 (pins 2,4 pulled)', kind='conn',
                  rect=(17.9, 4.0, 42.7, 11.0), label=(30.3, 2.6)))

PL3 = {1: 'L2F', 2: 'L2F', 4: 'PUMP', 5: None, 6: 'L1F', 7: 'HI', 8: 'MED', 9: 'LO'}
for k, net in PL3.items():
    P('PL3', k, 89.3, 28.5 + 3.96 * (k - 1), net, 1.7, 3.2, 2.3, hv=True)
COMPS.append(dict(ref='PL3', value='Molex 26-60-4100 (pins 3,10 pulled)', kind='conn',
                  rect=(85.8, 26.0, 92.8, 66.6), label=(89.3, 24.6)))

# fuses: one in each line conductor, straight after the terminal block, so everything on and behind the board is fused
FUSE = 'Fuse 5x20 mm T6.3A 250V ceramic, axial leads'
P('F1', '1', 81.5, 9.5, 'L2', 1.1, 2.4)
P('F1', '2', 81.5, 34.9, 'L2F', 1.1, 2.4)
COMPS.append(dict(ref='F1', value=FUSE, kind='box', rect=(78.9, 11.8, 84.1, 32.6), label=(81.5, 22.2), rot=90, text='F1 T6.3A'))
P('F2', '1', 76.0, 19.5, 'L1', 1.1, 2.4)
P('F2', '2', 76.0, 44.9, 'L1F', 1.1, 2.4)
COMPS.append(dict(ref='F2', value=FUSE, kind='box', rect=(73.4, 21.8, 78.6, 42.6), label=(76.0, 32.2), rot=90, text='F2 T6.3A'))
# thermally protected varistor across the fused line, at the transformer plug
P('RV1', '1', 20.4, 16.0, 'L1F', 1.0, 2.2)
P('RV1', '2', 28.32, 16.0, 'L2F', 1.0, 2.2)
COMPS.append(dict(ref='RV1', value='Thermally protected varistor 300 VAC 14 mm (Littelfuse TMOV14RP300E)', kind='box',
                  rect=(15.8, 13.0, 32.9, 19.0), label=(24.36, 16.0), rot=0, text='RV1'))
# RC snubber across the pump load
P('C20', '1', 59.5, 25.0, 'L2F', 0.9, 2.0)
P('C20', '2', 59.5, 35.0, 'SNB', 0.9, 2.0)
COMPS.append(dict(ref='C20', value='47nF X2 305 VAC film, 10 mm pitch', kind='box', rect=(56.9, 23.5, 62.1, 36.5),
                  label=(59.5, 30.0), rot=90, text='C20 X2'))
flat('R21', '100R 1W', 62.0, 38.0, 72.0, 38.0, 'SNB', 'PUMP', drill=0.9, pad=2.0)

# ================================================================ 24 V side
TB2 = ['G2', 'G1', 'Y1', 'Y', 'R', 'O', 'C', 'W2', 'H1', 'H2']      # pin 1..10
for i, net in enumerate(TB2):
    P('TB2', i + 1, 69.5 - 5.0 * i, 141.0, net, 1.3, 2.6)
COMPS.append(dict(ref='TB2', value='Phoenix Contact 1935242 (10-pole 5.0 mm)', kind='conn',
                  rect=(21.9, 136.6, 72.1, 145.2), label=(76.2, 144.2)))
PL2 = {1: 'C', 2: 'CR1IN', 3: 'R', 4: 'Y', 5: 'YSW', 6: None, 8: 'HTR', 9: None, 10: 'C'}
for k, net in PL2.items():
    P('PL2', k, 89.3, 83.1 + 3.96 * (k - 1), net, 1.7, 3.2, 2.3)
COMPS.append(dict(ref='PL2', value='Molex 26-60-4100 (pin 7 pulled)', kind='conn',
                  rect=(85.8, 80.6, 92.8, 121.2), label=(89.3, 79.4)))

# 24 V input: self-resetting fuse, then a surge clamp, then the "24 V present" lamp
P('F3', '1', 43.5, 58.0, 'RIN', 1.0, 2.0)
P('F3', '2', 43.5, 63.1, 'R', 1.0, 2.0)
COMPS.append(dict(ref='F3', value='PTC resettable fuse 1.6 A hold, 72 V (Littelfuse RXEF160)', kind='box',
                  rect=(41.9, 53.0, 45.1, 68.1), label=(43.5, 60.55), rot=90, text='F3 PTC'))
tp('TP1', 40.0, 60.0, 'C', 'C')
flat('TVS1', 'TVS 51 V bidirectional 600 W (P6KE51CA)', 39.5, 66.5, 39.5, 79.0, 'R', 'C', kind='diode')
stand('D9', DIO, 43.0, 70.8, 0, 5.0, 'R', 'L7A', kind='dv', cath='lead')
stand('R19', '4k7', 43.0, 78.5, 0, 5.0, 'L7A', 'LD7A', lab=(45.1, 81.0))
led('LD7', 'LED green 3 mm 2 mA', 41.5, 87.0, 44.04, 'C', 'LD7A', lab=(38.3, 85.4))

# the two 24 V logic relays, next to the control plug
relay_h('CR2', R_AU, 51.7, 96.0, top=('Y', None, 'YSW'), bot=('R', None, 'CR1IN'), coil=('CR2P', 'CR2N'))
relay_h('CR1', R_AU, 51.7, 110.0, top=('FRET', None, 'C'), bot=('Y1', None, 'YSW'), coil=('CR1P', 'CR1N'))

# coil supplies: series resistor at the thermostat strip, then bridge + film capacitor at the relay
RS = '68R 1W'
flat('R4', RS, 34.5, 123.0, 34.5, 133.0, 'DRA', 'W2')
flat('R5', RS, 29.5, 123.0, 29.5, 133.0, 'CR2A', 'H1')
flat('R6', RS, 64.5, 123.0, 64.5, 133.0, 'FR1A', 'G1')
flat('R7', RS, 69.5, 123.0, 69.5, 133.0, 'FR2A', 'G2')
flat('R8', RS, 51.0, 122.5, 61.0, 122.5, 'CR1A', 'CR1IN')
coil_block(11, 'DR', 11.0, 68.5, 'DRA', 'C', 'DRP', 'DRN', 'LD1', 'R13', 'C3')
coil_block(31, 'FR1', 25.5, 68.5, 'FR1A', 'FRET', 'FR1P', 'FR1N', 'LD2', 'R14', 'C5')
coil_block(41, 'FR2', 48.5, 74.0, 'FR2A', 'FRET', 'FR2P', 'FR2N', 'LD4', 'R16', 'C6')
coil_block(21, 'CR2', 36.0, 91.0, 'CR2A', 'C', 'CR2P', 'CR2N', 'LD3', 'R15', 'C4')
coil_block(51, 'CR1', 37.5, 113.0, 'CR1A', 'C', 'CR1P', 'CR1N', 'LD6', 'R18', 'C7')

# pump relay supply: half-wave, because the delay timer that switches it has to share the 24 V common
stand('R17', '10k', 63.0, 74.0, 5.0, 0, 'PDRD', 'LD5K', lab=(65.5, 72.0))
led('LD5', LEDV, 70.5, 74.0, 73.04, 'LD5K', 'PDRP')
fcap('C1', CF, 63.5, 82.0, 68.5, 82.0, 'C', 'PDRP')
fcap('C11', CF, 71.5, 82.0, 76.5, 82.0, 'PDRP', 'C')
fcap('C12', CF, 78.5, 71.0, 83.5, 71.0, 'PDRP', 'C')
stand('D1', DIO, 80.5, 78.5, 0, 5.0, 'R', 'PDRS', kind='dv', cath='lead')
stand('R3', '47R 1W', 83.5, 78.5, 0, 5.0, 'PDRP', 'PDRS', lab=(83.5, 86.2))
stand('D3', DIO, 63.5, 89.5, 5.0, 0, 'PDRP', 'PDRD', kind='dv', cath='body', lab=(66.0, 91.6))
to92('Q1', 71.5, 89.5, ('C', 'GATE', 'PDRD'))
stand('R12', '100k', 80.5, 88.0, 0, 5.0, 'VDD', 'GATE', lab=(82.6, 90.5))

# pump delay timer: two counter-timers and a Schmitt NAND, no timing electrolytic
U1N = ['RTC1', 'CTC1', 'RS1', None, 'C', 'NO', 'C', 'NS', 'VDD', 'C', None, 'VDD', 'TESTB', 'VDD']
U2N = ['RTC2', 'CTC2', 'RS2', None, 'C', 'OC', 'C', 'NR', 'VDD', 'C', None, 'VDD', 'TESTB', 'VDD']
U3N = ['NO', 'NO', 'OC', 'PQ', 'NSP', 'NPQ', 'C', 'NR', 'PQ', 'NPQ', None, 'VDD', 'VDD', 'VDD']     # fourth gate unused, inputs tied high
dip14('U1', 'CD4541BE', 4.0, 92.0, U1N, '4541')
dip14('U2', 'CD4541BE', 4.0, 119.5, U2N, '4541')
dip14('U3', 'CD4093BE', 22.5, 96.5, U3N, '4093')
# on-delay RC above U1, off-delay RC between U1 and U2
stand('R1', '39k 1%', 2.75, 81.0, 0, 5.0, 'X1', 'RTC1', lab=(2.75, 79.0))
ccap('C2', '10nF 63V film 5%', 5.4, 81.0, 5.4, 86.0, 'X1', 'CTC1')
stand('R2', '82k', 8.05, 81.0, 0, 5.0, 'X1', 'RS1', lab=(8.05, 79.0))
stand('R22', '130k 1%', 2.75, 111.0, 0, 5.0, 'X2', 'RTC2', lab=(2.75, 113.5))
ccap('C13', '10nF 63V film 5%', 5.4, 111.0, 5.4, 116.0, 'X2', 'CTC2')
stand('R23', '270k', 8.05, 111.0, 0, 5.0, 'X2', 'RS2', lab=(8.05, 113.5))
ccap('C8', '100nF 50V X7R', 13.5, 89.0, 18.5, 89.0, 'VDD', 'C')
ccap('C14', '100nF 50V X7R', 14.2, 119.5, 14.2, 124.5, 'VDD', 'C')
ccap('C10', '100nF 50V X7R', 25.5, 90.5, 30.5, 90.5, 'C', 'VDD')
stand('R24', '100k', 13.3, 109.3, 4.7, -0.3, 'NS', 'NSP', lab=(15.6, 110.9))       # power-up preset: pump runs first
ccap('C15', '1uF 50V X7R', 18.0, 112.0, 18.0, 117.0, 'NSP', 'C')
stand('R25', '1k', 33.0, 109.2, 0, -5.0, 'PQ', 'GATE', lab=(33.0, 102.2))
# O sense, as rev C
to92('Q2', 19.5, 121.0, ('C', 'OG', 'NO'))
stand('R26', '100k', 27.0, 115.5, 0, 5.0, 'VDD', 'NO', lab=(25.0, 115.5))
stand('D2', '1N4148', 18.4, 128.5, 0, 5.0, 'O', 'OPK', kind='dv', cath='lead', lab=(18.4, 126.5))
stand('R10', '100k', 21.0, 128.5, 0, 5.0, 'OG', 'OPK', lab=(21.0, 126.5))
ccap('C9', '1uF 50V X7R', 23.6, 128.5, 23.6, 133.5, 'C', 'OPK')
stand('R11', '47k', 26.3, 128.5, 0, 5.0, 'OG', 'C', lab=(26.3, 126.5))
# timer supply
flat('R9', '2k2 0.6W', 80.5, 96.0, 80.5, 106.0, 'PDRP', 'VDD')
flat('DZ1', '12V zener 1.3W (BZX85C12)', 83.5, 96.0, 83.5, 106.0, 'VDD', 'C', kind='diode', band='a')
ccap('C16', '1uF 50V X7R', 82.0, 110.0, 82.0, 115.0, 'VDD', 'C')
# test jumper and call lamp
stand('R27', '100k', 13.9, 96.0, 0, 5.0, 'VDD', 'TESTB', lab=(15.9, 98.5))
P('JP1', '1', 13.9, 104.0, 'TESTB', 1.0, 1.7)
P('JP1', '2', 13.9, 106.54, 'C', 1.0, 1.7)
COMPS.append(dict(ref='JP1', value='2-pin header 2.54 mm + jumper (parked on one pin)', kind='jp', rect=(12.6, 102.7, 15.2, 107.8), label=(16.6, 105.3)))
stand('R20', '15k', 10.8, 138.0, 5.0, 0, 'OC', 'LD8A', lab=(13.3, 136.0))
led('LD8', 'LED yellow 3 mm 2 mA', 18.34, 141.8, 15.8, 'C', 'LD8A', lab=(13.0, 141.8))
tp('TP3', 33.0, 96.5, 'VDD', '+12')
tp('TP5', 33.0, 113.5, 'PQ', 'PUMP')


def netname(p):
    return p['net'] or f"~{p['ref']}.{p['pin']}"


NC_HV = {netname(p) for p in PADS if p['net'] is None and p['hv']}


def is_hv(n):
    return n in HV or n in NC_HV


CLR_HV_LV = 5.0      # line to 24 V (revs A-C: 3.2)
CLR_LEGS = 3.2       # L1 side to L2 side
CLR_HV = 1.5         # between line nets on the same side (across an open relay contact)
CLR_LV = 0.4


def clr(a, b):
    """copper-to-copper clearance rule between two nets, mm"""
    if a == b:
        return 0.0
    ha, hb = is_hv(a), is_hv(b)
    if ha and hb:
        return CLR_HV if (a in OTHER_LEG) == (b in OTHER_LEG) else CLR_LEGS
    if ha != hb:
        return CLR_HV_LV
    return CLR_LV


def width(n):
    """2 oz copper. Line trunks 1.6 mm, switched fan and pump lines 1.2 mm, 24 V 0.5 mm (0.8 mm in the hand-placed corridor)."""
    if n in ('L1', 'L2', 'L1F', 'L2F'):
        return 1.6
    if n in HV:
        return 1.2
    return 0.8 if n in WIDE_LV else 0.5


WIDE_LV = set()     # 0.5 mm of 2 oz copper carries 2.4 A for a 10 K rise; the 24 V side is limited to 1.6 A by F3


VIA_D, VIA_DRILL = 1.3, 0.6
EDGE_CLR = 1.0
HOLE_KEEP = HOLE_D / 2 + 1.5          # 24 V copper to a mounting hole centre
HOLE_KEEP_HV = 5.0                    # line copper to a mounting hole centre (room for a metal screw head)
PIN_KEEP = 3.0
SLOT_KEEP = 0.5                       # copper to the edge of a routed slot

# Every line-voltage trace is placed by hand (layer, width, points). Solder side unless it has to cross.
PREROUTE = {
    'L1':  [dict(layer='B', w=1.6, pts=[(65.5, 13.5), (65.5, 17.5), (67.5, 19.5), (76.0, 19.5)])],
    'L2':  [dict(layer='B', w=1.6, pts=[(75.5, 13.5), (77.5, 13.5), (81.5, 9.5)])],
    'L1F': [dict(layer='B', w=1.6, pts=[(20.4, 7.5), (20.4, 30.5), (68.25, 30.5), (68.25, 49.04)]),
            dict(layer='B', w=1.6, pts=[(20.4, 30.5), (20.0, 32.0), (20.0, 43.54)]),
            dict(layer='B', w=1.6, pts=[(64.5, 49.04), (74.5, 49.04), (76.0, 47.5), (76.0, 44.9)]),
            dict(layer='B', w=1.6, pts=[(76.0, 44.9), (79.4, 48.3), (89.3, 48.3)])],
    'L2F': [dict(layer='B', w=1.6, pts=[(28.32, 7.5), (28.32, 25.0), (81.5, 25.0), (81.5, 34.9)]),
            dict(layer='B', w=1.6, pts=[(81.5, 34.9), (84.0, 32.46), (89.3, 32.46), (89.3, 28.5)])],
    'FANA': [dict(layer='B', w=1.2, pts=[(20.0, 48.58), (23.5, 48.58), (23.5, 43.54), (34.5, 43.54)])],
    'FANB': [dict(layer='B', w=1.2, pts=[(27.0, 38.5), (53.75, 38.5), (53.75, 49.04), (57.5, 49.04)])],
    'FANX': [dict(layer='B', w=1.2, pts=[(27.0, 48.58), (36.0, 48.58), (36.46, 49.04), (50.0, 49.04)])],
    'HI':  [dict(layer='F', w=1.2, pts=[(50.0, 44.0), (53.75, 44.0), (53.75, 57.5), (84.75, 57.5), (84.75, 52.26), (89.3, 52.26)])],
    'MED': [dict(layer='B', w=1.2, pts=[(57.5, 44.0), (61.0, 44.0), (61.0, 57.5), (83.0, 57.5), (84.28, 56.22), (89.3, 56.22)])],
    'LO':  [dict(layer='B', w=1.2, pts=[(57.5, 54.08), (57.5, 60.4), (87.0, 60.4), (89.3, 60.18)])],
    'PUMP': [dict(layer='F', w=1.2, pts=[(64.5, 44.0), (72.0, 44.0)]),
             dict(layer='B', w=1.2, pts=[(72.0, 38.0), (72.0, 44.0)]),
             dict(layer='B', w=1.2, pts=[(72.0, 40.4), (89.3, 40.38)])],
    'SNB': [dict(layer='B', w=1.2, pts=[(59.5, 35.0), (62.0, 37.5), (62.0, 38.0)])],
    # 24 V from the transformer plug comes down a corridor on the component side, between the two relay pairs
    'RIN': [dict(layer='F', w=0.8, pts=[(40.2, 7.5), (43.0, 9.5), (43.0, 56.5), (43.5, 57.0), (43.5, 58.0)])],
}
PRESEED = {
    'C': [dict(layer='F', w=0.8, pads=[('PL1', '5'), ('TP1', '1')],
               pts=[(36.24, 7.5), (36.24, 10.6), (41.5, 10.6), (41.5, 55.0), (40.0, 56.5), (40.0, 60.0)])],
}
# no copper on the component side under the two fuses (their end caps are live)
TOP_KEEPOUT = [(78.6, 11.5, 84.4, 32.9), (73.1, 21.5, 78.9, 42.9)]

NETS = {}
for p in PADS:
    if p['net']:
        NETS.setdefault(p['net'], []).append(p)

if __name__ == '__main__':
    print(len(PADS), 'pads', len(NETS), 'nets', len(COMPS), 'components')
    for n, ps in sorted(NETS.items()):
        print(f"{n:6s}", ' '.join(f"{p['ref']}.{p['pin']}" for p in ps))
    print('single-pad nets:', [n for n, ps in NETS.items() if len(ps) < 2])
    # body overlap check (rectangles only)
    def body(c):
        if 'rect' in c: return c['rect']
        if 'circle' in c: x, y, r = c['circle']; return (x - r, y - r, x + r, y + r)
        if 'line' in c:
            x0, y0, x1, y1 = c['line']; r = 1.35 if c['kind'] == 'dv' else 1.15
            return (min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r)
        if 'ends' in c: xa, ya, xb, yb = c['ends']; return (min(xa, xb) - 1.4, min(ya, yb) - 1.4, max(xa, xb) + 1.4, max(ya, yb) + 1.4)
    import itertools
    for a, b in itertools.combinations(COMPS, 2):
        ra, rb = body(a), body(b)
        if ra[0] < rb[2] - 0.05 and rb[0] < ra[2] - 0.05 and ra[1] < rb[3] - 0.05 and rb[1] < ra[3] - 0.05:
            print('BODY OVERLAP', a['ref'], b['ref'], ra, rb)
    # pad-to-pad spacing
    import math
    for a, b in itertools.combinations(PADS, 2):
        d = math.hypot(a['x'] - b['x'], a['y'] - b['y']) - max(a['sx'], a['sy']) / 2 - max(b['sx'], b['sy']) / 2
        if a['net'] != b['net'] and d < 0.5: print('PAD GAP', a['ref'], a['pin'], b['ref'], b['pin'], round(d, 2))
