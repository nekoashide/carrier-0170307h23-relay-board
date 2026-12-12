import json, math, os, csv, collections
from design import *
from gerbonara.newstroke import Newstroke

OUT = 'out'; FAB = os.path.join(OUT, 'fab')
os.makedirs(FAB, exist_ok=True)
routes = json.load(open('routes.json'))
font = Newstroke()

# ------------------------------------------------------------------ silkscreen primitives
SILK = []          # (x1,y1,x2,y2,w)
def sl(x1, y1, x2, y2, w=0.15): SILK.append((x1, y1, x2, y2, w))
def srect(x0, y0, x1, y1, w=0.15):
    sl(x0, y0, x1, y0, w); sl(x1, y0, x1, y1, w); sl(x1, y1, x0, y1, w); sl(x0, y1, x0, y0, w)
def scircle(cx, cy, r, w=0.15, n=48):
    pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]): sl(*a, *b, w)
def stext(x, y, s, size=1.2, w=0.15, rot=0, h='center', v='middle'):
    if rot == 90:      # reads bottom to top
        for stroke in font.render(s, size=size, x0=0, y0=0, rotation=0, h_align=h, v_align=v):
            for a, b in zip(stroke, stroke[1:]): sl(x + a[1], y - a[0], x + b[1], y - b[0], w)
        return
    for stroke in font.render(s, size=size, x0=x, y0=y, rotation=rot, h_align=h, v_align=v):
        for a, b in zip(stroke, stroke[1:]): sl(a[0], a[1], b[0], b[1], w)

LEDTXT = {'LD1': 'DR', 'LD2': 'FR1', 'LD3': 'CR2', 'LD4': 'FR2', 'LD5': 'PUMP', 'LD6': 'CR1', 'LD7': '24V', 'LD8': 'CALL'}
for c in COMPS:
    k = c['kind']
    if k == 'relay':
        srect(*c['rect'], w=0.2)
        lx, ly = c['label']
        if c['rot'] == 90:
            stext(lx - 1.1, ly, c['ref'], 1.6, 0.2, rot=90); stext(lx + 1.5, ly, c['value'].split()[-1], 1.0, 0.12, rot=90)
        else:
            stext(lx, ly - 0.9, c['ref'], 1.6, 0.2); stext(lx, ly + 1.5, c['value'].split()[-1], 1.0, 0.12)
    elif k == 'conn':
        srect(*c['rect'], w=0.2); stext(*c['label'], c['ref'], 1.3, 0.17)
    elif k == 'to92':
        srect(*c['rect']); stext(*c['label'], c['ref'], 1.0, 0.13)
        gx, gy = c['sgd']
        for i, ch in enumerate('SGD'): stext(gx + 2.5 * i, gy, ch, 0.8, 0.11)
    elif k in ('ccap', 'fcap', 'jp'):
        srect(*c['rect']); lx, ly = c['label']; stext(lx, ly, c['ref'] if k != 'jp' else 'TEST', 0.8 if k != 'fcap' else 1.0, 0.11)
    elif k == 'dip14':
        x0, y0, x1, y1 = c['rect']; srect(x0, y0, x1, y1, w=0.2); xm = (x0 + x1) / 2
        sl(xm - 1.0, y0, xm - 1.0, y0 + 0.8); sl(xm + 1.0, y0, xm + 1.0, y0 + 0.8); sl(xm - 1.0, y0 + 0.8, xm + 1.0, y0 + 0.8)
        lx, ly = c['label']; stext(lx - 1.0, ly, c['ref'], 1.1, 0.14, rot=90); stext(lx + 1.2, ly, c['mark'], 0.9, 0.12, rot=90)
        sl(x0 - 1.5, y0 + 1.6, x0 - 1.5, y0 + 2.4, 0.3)
    elif k in ('resv', 'dv'):
        x0, y0, x1, y1 = c['line']; r = 1.15 if k == 'resv' else 1.35
        scircle(x0, y0, r, 0.13, 24)
        d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d
        sl(x0 + ux * r, y0 + uy * r, x1 - ux * 1.0, y1 - uy * 1.0, 0.13)
        if k == 'dv':      # bar across the lead at the cathode end
            bx, by = (x0 + ux * (r + 0.35), y0 + uy * (r + 0.35)) if c['cath'] == 'body' else (x1 - ux * 1.35, y1 - uy * 1.35)
            sl(bx - uy * 0.7, by + ux * 0.7, bx + uy * 0.7, by - ux * 0.7, 0.25)
    elif k == 'led':
        cx, cy, r = c['circle']; scircle(cx, cy, r, 0.13, 32)
        ka = next(p for p in PADS if p['ref'] == c['ref'] and p['pin'] == 'K')
        sx_ = cx + (r + 0.0) * (1 if ka['x'] > cx else -1); sl(sx_, cy - 1.0, sx_, cy + 1.0, 0.25)      # flat = cathode side
        stext(*c['label'], LEDTXT[c['ref']], 1.0, 0.15)
    elif k == 'box':
        srect(*c['rect'], w=0.2); stext(*c['label'], c['text'], 1.0, 0.13, rot=c.get('rot', 0))
    elif k == 'tp':
        cx, cy, r = c['circle']; scircle(cx, cy, r, 0.13, 24)
    elif k in ('res', 'diode'):
        xa, ya, xb, yb = c['ends']; bl = 6.3 if k == 'res' else 5.6
        d = math.hypot(xb - xa, yb - ya); ux, uy = (xb - xa) / d, (yb - ya) / d; mx, my = (xa + xb) / 2, (ya + yb) / 2
        p0 = (mx - ux * bl / 2, my - uy * bl / 2); p1 = (mx + ux * bl / 2, my + uy * bl / 2); nx, ny = -uy * 1.3, ux * 1.3
        sl(p0[0] + nx, p0[1] + ny, p1[0] + nx, p1[1] + ny); sl(p0[0] - nx, p0[1] - ny, p1[0] - nx, p1[1] - ny)
        sl(p0[0] + nx, p0[1] + ny, p0[0] - nx, p0[1] - ny); sl(p1[0] + nx, p1[1] + ny, p1[0] - nx, p1[1] - ny)
        sl(xa + ux * 1.2, ya + uy * 1.2, *p0); sl(*p1, xb - ux * 1.2, yb - uy * 1.2)
        if c.get('band'):
            q = p0 if c['band'] == 'a' else p1; sgn = 1 if c['band'] == 'a' else -1
            sl(q[0] + sgn * ux * 0.9 + nx, q[1] + sgn * uy * 0.9 + ny, q[0] + sgn * ux * 0.9 - nx, q[1] + sgn * uy * 0.9 - ny, 0.3)
        stext(mx, my, c['ref'], 0.9, 0.12, rot=90 if abs(uy) > abs(ux) else 0)
# small reference text beside the stand-up parts and capacitors that have room for it
for ref, x, y in (('R13', 13.5, 66.9), ('R14', 28.0, 66.9), ('R16', 51.0, 72.4), ('R17', 65.5, 72.4), ('R15', 38.5, 89.4), ('R18', 40.0, 111.4)):
    stext(x, y, ref, 0.7, 0.1)
for p in PADS:
    if p['ref'] == 'TB2': stext(p['x'], 135.4, p['net'], 1.1, 0.15)
stext(22.4, 144.0, '10', 0.8, 0.11, h='right'); stext(71.6, 144.0, '1', 0.8, 0.11, h='left')
stext(65.5, 20.9, 'L1', 1.2, 0.17); stext(71.5, 21.6, 'L2', 1.2, 0.17)
stext(18.6, 12.4, '1', 0.9, 0.12); stext(42.2, 12.4, '6', 0.9, 0.12)
for ref, y1, y10 in (('PL3', 28.5, 64.14), ('PL2', 83.1, 118.74)):
    stext(84.9, y1 - 1.6, '1', 0.9, 0.12, h='right')
stext(58.0, 3.2, 'LINE VOLTAGE 208/230 V', 1.0, 0.14, h='left')
stext(45.5, 14.5, 'DISCONNECT', 0.9, 0.13, h='left'); stext(45.5, 16.1, 'POWER FIRST', 0.9, 0.13, h='left')
stext(2.0, 58.0, '24 V', 1.0, 0.14, h='left'); stext(2.0, 59.8, 'BELOW', 1.0, 0.14, h='left')
stext(40.0, 62.3, 'C', 0.9, 0.13); stext(34.8, 96.5, '+12', 0.8, 0.11, h='left'); stext(34.8, 113.5, 'PQ', 0.8, 0.11, h='left')
# title and the technician's legend, bottom right
X0, Y0 = 73.6, 123.6
for i, (txt, sz, w) in enumerate((('FAN COIL RELAY BOARD', 1.15, 0.16), ('FITS AS 0170307H23', 0.95, 0.13), ('REV D  NOT OEM  UNTESTED', 0.85, 0.12))):
    stext(X0, Y0 + 1.75 * i, txt, sz, w, h='left')
LEG = ['LAMP ON = COIL HAS VOLTAGE', '24V OFF: F1 F2 XFMR F3', 'CALL ON, PUMP OFF:', ' ON DELAY 30 S', 'CALL OFF, PUMP ON:', ' OFF DELAY 100 S',
       'TEST: DELAYS', ' UNDER 1 S', 'METER BLACK', ' LEAD ON C']
for i, txt in enumerate(LEG): stext(X0, Y0 + 5.7 + 1.4 * i, txt, 0.8, 0.11, h='left')
# keep silk off the solder-mask openings
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from drc import pad_geom, seg_geom
openings = unary_union([LineString([(a_, b_), (c_, d_)]).buffer(e_ / 2 + 0.3) for a_, b_, c_, d_, e_ in SLOTS] + [pad_geom(p).buffer(0.25) for p in PADS] + [Point(h).buffer(HOLE_D / 2 + 0.3) for h in HOLES] + [Point(x, y).buffer(d / 2 + 0.3) for x, y, d in PINHOLES])
clipped = []
for (x1, y1, x2, y2, w) in SILK:
    g = LineString([(x1, y1), (x2, y2)]).difference(openings)
    for part in ([g] if g.geom_type == 'LineString' else getattr(g, 'geoms', [])):
        if part.is_empty or part.length < 0.05: continue
        (a, b) = part.coords[0], part.coords[-1]; clipped.append((a[0], a[1], b[0], b[1], w))
SILK = clipped

# ------------------------------------------------------------------ gerber writer
def fmt(v): return str(int(round(v * 1e6)))
class Gerber:
    def __init__(self, func, polarity='Positive'):
        self.ap = {}; self.body = []; self.func = func; self.pol = polarity; self.cur = None
    def aperture(self, key):
        if key not in self.ap: self.ap[key] = 10 + len(self.ap)
        d = self.ap[key]
        if d != self.cur: self.body.append(f'D{d}*'); self.cur = d
    def flash(self, x, y, sx, sy=None):
        if sy is None or abs(sx - sy) < 1e-6: self.aperture(('C', round(sx, 4)))
        else: self.aperture(('O', round(sx, 4), round(sy, 4)))
        self.body.append(f'X{fmt(x)}Y{fmt(H - y)}D03*')
    def line(self, x1, y1, x2, y2, w):
        self.aperture(('C', round(w, 4)))
        self.body.append(f'X{fmt(x1)}Y{fmt(H - y1)}D02*'); self.body.append(f'X{fmt(x2)}Y{fmt(H - y2)}D01*')
    def write(self, path):
        with open(path, 'w') as f:
            f.write('%TF.GenerationSoftware,relayboard,export.py,1.0*%\n')
            f.write(f'%TF.FileFunction,{self.func}*%\n%TF.FilePolarity,{self.pol}*%\n')
            f.write('%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\nG01*\n')
            for key, d in self.ap.items():
                if key[0] == 'C': f.write(f'%ADD{d}C,{key[1]:.4f}*%\n')
                else: f.write(f'%ADD{d}O,{key[1]:.4f}X{key[2]:.4f}*%\n')
            f.write('\n'.join(self.body) + '\nM02*\n')

MASK_EXP = 0.1
cu = {'F': Gerber('Copper,L1,Top'), 'B': Gerber('Copper,L2,Bot')}
mask = {'F': Gerber('Soldermask,Top', 'Negative'), 'B': Gerber('Soldermask,Bot', 'Negative')}
for L in 'FB':
    for p in PADS:
        cu[L].flash(p['x'], p['y'], p['sx'], p['sy'])
        mask[L].flash(p['x'], p['y'], p['sx'] + MASK_EXP, p['sy'] + MASK_EXP)
    for net, r in routes.items():
        for s in r['segs']:
            if s['layer'] == L: cu[L].line(*s['a'], *s['b'], s['w'])
        for v in r['vias']: cu[L].flash(v['x'], v['y'], VIA_D)
    for h in HOLES: mask[L].flash(h[0], h[1], HOLE_D + 0.4)
    for x, y, d in PINHOLES: mask[L].flash(x, y, d + 0.4)
silk = Gerber('Legend,Top')
for (x1, y1, x2, y2, w) in SILK: silk.line(x1, y1, x2, y2, w)
edge = Gerber('Profile,NP')
for a, b in (((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))): edge.line(*a, *b, 0.1)
for (sx0, sy0, sx1, sy1, sw) in SLOTS:      # routed slots, drawn as closed outlines
    d = math.hypot(sx1 - sx0, sy1 - sy0); ux, uy = (sx1 - sx0) / d, (sy1 - sy0) / d; nx, ny = -uy * sw / 2, ux * sw / 2
    pts = [(sx0 + nx, sy0 + ny), (sx1 + nx, sy1 + ny)]
    for k in range(1, 12): ang = math.atan2(ny, nx) - math.pi * k / 12; pts.append((sx1 + sw / 2 * math.cos(ang), sy1 + sw / 2 * math.sin(ang)))
    pts += [(sx1 - nx, sy1 - ny), (sx0 - nx, sy0 - ny)]
    for k in range(1, 12): ang = math.atan2(-ny, -nx) - math.pi * k / 12; pts.append((sx0 + sw / 2 * math.cos(ang), sy0 + sw / 2 * math.sin(ang)))
    pts.append(pts[0])
    for p_, q_ in zip(pts, pts[1:]): edge.line(*p_, *q_, 0.1)
N = 'relayboard-revD'
cu['F'].write(f'{FAB}/{N}-F_Cu.gbr'); cu['B'].write(f'{FAB}/{N}-B_Cu.gbr')
mask['F'].write(f'{FAB}/{N}-F_Mask.gbr'); mask['B'].write(f'{FAB}/{N}-B_Mask.gbr')
silk.write(f'{FAB}/{N}-F_Silkscreen.gbr'); edge.write(f'{FAB}/{N}-Edge_Cuts.gbr')

def excellon(path, holes, plated):
    tools = sorted({d for _, _, d in holes})
    with open(path, 'w') as f:
        f.write('M48\n; DRILL file {} holes\n'.format('plated' if plated else 'non-plated'))
        f.write('; #@! TF.FileFunction,{},1,2,{}\n'.format('Plated' if plated else 'NonPlated', 'PTH' if plated else 'NPTH'))
        f.write('FMAT,2\nMETRIC\n')
        for i, d in enumerate(tools): f.write(f'T{i+1}C{d:.3f}\n')
        f.write('%\nG90\nG05\n')
        for i, d in enumerate(tools):
            f.write(f'T{i+1}\n')
            for x, y, dd in holes:
                if dd == d: f.write(f'X{x:.3f}Y{H - y:.3f}\n')
        f.write('T0\nM30\n')
pth = [(p['x'], p['y'], p['drill']) for p in PADS]
for r in routes.values(): pth += [(v['x'], v['y'], VIA_DRILL) for v in r['vias']]
excellon(f'{FAB}/{N}-PTH.drl', pth, True)
excellon(f'{FAB}/{N}-NPTH.drl', [(x, y, HOLE_D) for x, y in HOLES] + [(x, y, d) for x, y, d in PINHOLES], False)

# ------------------------------------------------------------------ BOM / netlist / placement
NOTE = {
 'TE Schrack RTD14024': 'Sealed 1-pole 16 A, AgNi, 24 VDC coil 1440 ohm. FR1 (fan feed) and PDR (pump). Its doubled pins use the RT2 hole pattern; check the 16 A pin drawing before ordering. RTE24024 fits the same pads if it differs.',
 'TE Schrack RTE24024': 'Sealed 2-pole 8 A, AgNi, 24 VDC coil 1440 ohm. FR2 (speed selection, both poles used).',
 'TE Schrack RTE25024': 'Sealed 2-pole 8 A, gold-plated AgNi contacts for the 24 V signal circuits: CR1, CR2 and DR (DR also switches the fan feed on its other pole).',
 'Fuse 5x20 mm T6.3A 250V ceramic, axial leads': 'Time-lag, 1500 A breaking capacity, pigtail leads formed to 25.4 mm (Littelfuse 215 series with leads). One in each line leg. 6.3 A is an assumption, see README.',
 'Thermally protected varistor 300 VAC 14 mm (Littelfuse TMOV14RP300E)': 'Two-lead version, 7.5 mm lead spacing. Its internal thermal element opens if the varistor overheats at end of life.',
 '47nF X2 305 VAC film, 10 mm pitch': 'Class X2 interference-suppression capacitor (Kemet R46 or WIMA MKP-X2 size). With R21 across the pump load.',
 '100R 1W': 'Metal film 1 W (Vishay PR01), 10 mm pitch. Snubber resistor; each switching pulse is about 3 mJ.',
 'PTC resettable fuse 1.6 A hold, 72 V (Littelfuse RXEF160)': 'Radial, 5.1 mm lead spacing. In the 24 V feed from the transformer. 1.6 A is an assumption, see README.',
 'TVS 51 V bidirectional 600 W (P6KE51CA)': 'Axial, 12.5 mm pitch. 43.6 V stand-off, above the 39.6 V peak of 28 VAC.',
 '10uF 50V film': 'Metallised polyester box capacitor, 5 mm pitch, about 7.2 x 8.5 x 14 mm (WIMA MKS2 10 uF 50 VDC). Check the body size of the exact part against the 7.2 x 8.5 mm outline.',
 '10nF 63V film 5%': 'Film capacitor, 5 mm pitch (WIMA MKS2 or FKP2). Sets the timer frequency with R1 / R22.',
 '68R 1W': 'Metal film 1 W, small body (Vishay PR01), 10 mm pitch. Dissipates about 0.07 W.',
 '47R 1W': 'Metal film 1 W (Vishay PR01), stood on end, 5 mm pitch. Dissipates about 0.13 W.',
 '1N4007': 'DO-41. Bridge diodes stand on end (5 mm pitch); the bar on the silkscreen marks the cathode lead.',
 '1N4148': 'DO-35, stood on end.',
 '12V zener 1.3W (BZX85C12)': 'DO-41, 10 mm pitch. Timer supply.',
 '2k2 0.6W': 'Metal film 0.6 W (Vishay MRS25), 10 mm pitch. At most 0.27 W.',
 'CD4541BE': 'Programmable timer, DIP-14 (Texas Instruments). U1 on delay, U2 off delay.',
 'CD4093BE': 'Quad Schmitt NAND, DIP-14. Call inverter and pump latch.',
 '2N7000': 'TO-92, leads formed to 2.5 mm pitch (S-G-D). Q1 switches the pump relay, Q2 senses the O call.',
 'LED red 3 mm 2 mA': 'Low-current red LED across each relay coil.',
 'LED green 3 mm 2 mA': 'Low-current green LED: 24 V present.',
 'LED yellow 3 mm 2 mA': 'Low-current yellow LED: cooling call (O) seen by the timer.',
 '10k': '0.25 W, stood on end.', '15k': '0.25 W, stood on end.', '4k7': '0.25 W, stood on end.', '100k': '0.25 W, stood on end.', '47k': '0.25 W, stood on end.', '1k': '0.25 W, stood on end.',
 '39k 1%': '0.25 W 1 %, stood on end. On delay.', '82k': '0.25 W, stood on end.', '130k 1%': '0.25 W 1 %, stood on end. Off delay.', '270k': '0.25 W, stood on end.',
 '1uF 50V X7R': 'Leaded ceramic, 5 mm pitch.', '100nF 50V X7R': 'Leaded ceramic, 5 mm pitch.',
 '2-pin header 2.54 mm + jumper (parked on one pin)': 'TEST: fit the jumper to shorten both delays to under a second.',
 'Test point, 1.0 mm hole (optional loop Keystone 5001)': 'TP1 = C, TP3 = +12 V, TP5 = pump drive (PQ).',
 'Phoenix Contact 1935174 (3-pole 5.0 mm, centre unused)': 'Line terminal. Centre pole left empty so L1 and L2 sit 10 mm apart; its pin drops through an unplated hole.',
 'Molex 26-60-4060 (pins 2,4 pulled)': 'KK 396-style header. Pitch and pin pattern confirmed from photos; the maker is a best guess, so check the harness.',
 'Molex 26-60-4100 (pins 3,10 pulled)': 'KK 396-style header. Pitch and pin pattern confirmed from photos; the maker is a best guess, so check the harness.',
 'Molex 26-60-4100 (pin 7 pulled)': 'KK 396-style header. Pitch and pin pattern confirmed from photos; the maker is a best guess, so check the harness.',
 'Phoenix Contact 1935242 (10-pole 5.0 mm)': 'Thermostat strip.',
}
missing = sorted({c['value'] for c in COMPS} - set(NOTE))
assert not missing, missing
groups = collections.OrderedDict()
for c in COMPS: groups.setdefault(c['value'], []).append(c['ref'])
with open(f'{OUT}/bom.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Qty', 'References', 'Value / part', 'Notes'])
    for val, refs in groups.items(): w.writerow([len(refs), ' '.join(refs), val, NOTE.get(val, '')])
SRC = {}
for n in ('L1', 'L2', 'L1F', 'L2F', 'FANA', 'FANX', 'FANB', 'HI', 'MED', 'LO', 'PUMP', 'R', 'C', 'O', 'W2', 'H1', 'G1', 'G2', 'H2', 'Y', 'Y1', 'YSW', 'HTR', 'CR1IN'):
    SRC[n] = 'Carrier wiring diagram A07271'
SRC['L1F'] = 'L1 after fuse F2 (rev D); PL1-1 and PL3-6 from copper traced on original boards'
SRC['L2F'] = 'L2 after fuse F1; PL1-3, PL3-1 and PL3-2 from copper traced on original boards'
SRC['RIN'] = '24 V from the transformer plug (PL1-6, traced on original boards), ahead of F3'
SRC['C'] += '; PL2-10 from copper traced on original boards'
with open(f'{OUT}/netlist.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Net', 'Class', 'Trace width mm', 'Pins', 'Basis'])
    for n in sorted(NETS):
        w.writerow([n, 'line' if n in HV else '24V', width(n), ' '.join(f"{p['ref']}.{p['pin']}" for p in NETS[n]),
                    SRC.get(n, 'designed (coil driver / timer internal node)')])
    for p in PADS:
        if p['net'] is None:
            w.writerow([netname(p), 'line' if p['hv'] else '24V', '', f"{p['ref']}.{p['pin']}", ('pad present on original with no copper on either side' if p['ref'].startswith('PL') else 'unused relay contact')])
with open(f'{OUT}/placement.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Ref', 'Pin', 'X mm', 'Y mm', 'Drill mm', 'Pad mm', 'Net'])
    for p in PADS: w.writerow([p['ref'], p['pin'], p['x'], p['y'], p['drill'], f"{p['sx']}x{p['sy']}", netname(p)])
json.dump(dict(silk=SILK), open('silk.json', 'w'))
print('fab files:', sorted(os.listdir(FAB)))
print('silk strokes', len(SILK), ' drills', len(pth), ' vias', sum(len(r['vias']) for r in routes.values()))
