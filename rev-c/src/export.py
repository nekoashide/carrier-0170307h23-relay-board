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

for c in COMPS:
    k = c['kind']
    if k == 'relay':
        srect(*c['rect'], w=0.2)
        lx, ly = c['label']; stext(lx, ly - 0.9, c['ref'], 1.6, 0.2)
        stext(lx, ly + 1.5, c['value'].split()[-1], 1.0, 0.12)
    elif k == 'conn':
        srect(*c['rect'], w=0.2); stext(*c['label'], c['ref'], 1.4, 0.18)
    elif k == 'to92':
        srect(*c['rect']); stext(*c['label'], c['ref'], 1.2)
        gx, gy = c['sgd']
        for i, ch in enumerate('SGD'): stext(gx + 2.5 * i, gy, ch, 0.9, 0.12)
    elif k == 'ccap':
        srect(*c['rect']); lx, ly = c['label']; stext(lx, ly, c['ref'], 0.9, 0.12)
    elif k == 'dip8':
        x0, y0, x1, y1 = c['rect']; srect(x0, y0, x1, y1, w=0.2)
        sl((x0 + x1) / 2 - 1.0, y0, (x0 + x1) / 2 - 1.0, y0 + 0.8); sl((x0 + x1) / 2 + 1.0, y0, (x0 + x1) / 2 + 1.0, y0 + 0.8)
        sl((x0 + x1) / 2 - 1.0, y0 + 0.8, (x0 + x1) / 2 + 1.0, y0 + 0.8)
        lx, ly = c['label']; stext(lx, ly - 0.9, c['ref'], 1.1, 0.14); stext(lx, ly + 1.2, '555', 0.9, 0.12)
        sl(x0 - 0.9, y0 + 0.9, x0 - 0.9, y0 + 1.7, 0.3)
    elif k == 'resv':
        x0, y0, x1, y1 = c['line']; scircle(x0, y0, 1.35, 0.13, 24); sl(x0, y0 + 1.35, x1, y1 - 1.0, 0.13)
        stext(*c['label'], c['ref'], 0.8, 0.11, h='left')
    elif k == 'led':
        cx, cy, r = c['circle']; scircle(cx, cy, r, 0.13, 32); stext(*c['label'], c['ref'], 0.8, 0.11, h='left')
    elif k == 'box':
        srect(*c['rect'], w=0.2); stext(*c['label'], c['text'], 1.0, 0.13, rot=c.get('rot', 0))
    elif k == 'ecap':
        cx, cy, r = c['circle']; scircle(cx, cy, r)
        px_, py_ = c['plus']; sl(px_ - 2.3, py_ - 1.6, px_ - 1.3, py_ - 1.6); sl(px_ - 1.8, py_ - 2.1, px_ - 1.8, py_ - 1.1)
        stext(cx, cy + r - 1.3, c['ref'], 1.1)
    elif k in ('res', 'diode'):
        xl, xr, y = c['axial']; bl = 6.3 if k == 'res' else 5.2
        x0, x1 = (xl + xr) / 2 - bl / 2, (xl + xr) / 2 + bl / 2
        srect(x0, y - 1.3, x1, y + 1.3); sl(xl + 1.2, y, x0, y); sl(x1, y, xr - 1.2, y)
        if k == 'diode':
            bx = x1 - 0.9 if c['band'] == 'r' else x0 + 0.9
            sl(bx, y - 1.3, bx, y + 1.3, 0.3)
            stext((xl + xr) / 2 + (-0.5 if c['band'] == 'r' else 0.5), y, c['ref'], 1.0, 0.13)
        else:
            stext((xl + xr) / 2, y, c['ref'], 1.0, 0.13)
for p in PADS:
    if p['ref'] == 'TB2': stext(p['x'], 135.2, p['net'], 1.2, 0.16)
stext(22.4, 141.0, '10', 0.9, 0.12, h='right'); stext(71.6, 141.0, '1', 0.9, 0.12, h='left')
stext(65.5, 20.2, 'L1', 1.3, 0.18); stext(75.5, 20.2, 'L2', 1.3, 0.18)
stext(20.4, 12.2, '1', 1.0, 0.13); stext(40.2, 12.2, '6', 1.0, 0.13)
for ref, y1, y10 in (('PL3', 28.5, 64.14), ('PL2', 83.1, 118.74)):
    stext(84.9, y1, '1', 1.0, 0.13, h='right'); stext(84.9, y10, '10', 1.0, 0.13, h='right')
stext(67.0, 4.2, 'LINE VOLTAGE 208/230 V', 1.0, 0.14)
stext(50.5, 64.4, 'FAN COIL RELAY BOARD', 1.6, 0.2, h='left')
stext(50.5, 67.0, 'FITS AS 0170307H23  REV C  NOT OEM', 1.0, 0.13, h='left')
stext(50.5, 69.2, '24 VAC CLASS 2 BELOW THIS LINE', 1.0, 0.13, h='left')
# keep silk off the solder-mask openings
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from drc import pad_geom, seg_geom
openings = unary_union([pad_geom(p).buffer(0.25) for p in PADS] + [Point(h).buffer(HOLE_D / 2 + 0.3) for h in HOLES] + [Point(x, y).buffer(d / 2 + 0.3) for x, y, d in PINHOLES])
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
N = 'relayboard-revC'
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
 'TE Schrack RTE24024': 'Sealed (wash-tight) DPDT 8 A, 24 VDC coil 1440 ohm 400 mW. Same footprint as RT424024. FR1 and PDR use one pole.',
 'TLC555CP': 'CMOS 555 timer, DIP-8. Used as a threshold switch for the pump delay.',
 '12V zener 0.5W': '1N5242B or BZX55C12, DO-35, 10 mm pitch. Clamps the timer supply.',
 '22k': '0.25 W 1 %. Sets pump on-delay.',
 '10k': '0.25 W. R9 feeds the timer supply; R13-R18 set about 2 mA in each indicator LED and stand on end (5 mm pitch).',
 '100k': '0.25 W.',
 '47k': '0.25 W.',
 '1uF 50V X7R': 'Leaded ceramic, 5 mm pitch.',
 '100nF 50V X7R': 'Leaded ceramic, 5 mm pitch.',
 'LED red 3 mm 2 mA': 'Low-current red LED, one across each relay coil. Lit means the relay is energised.',
 'Fuse 5x20 mm T4A 250V ceramic, axial leads': 'Time-lag, 1500 A breaking capacity, axial pigtail leads formed to 25.4 mm (Littelfuse 215 series). In the L2 return of the fan and pump.',
 'Varistor 300 VAC 10 mm': 'Radial disc, 7.5 mm pitch (Littelfuse V300LA10P). RV1 across L1 and fused L2, RV2 across the pump contact. Use UL 1449 recognised parts.',
 '1N4007': 'DO-41, 10 mm lead pitch.',
 '110R 1W': 'Metal film 1 W, small body (Vishay PR01), 10 mm pitch. Dissipates about 0.15 W.',
 '110k': '0.25 W 1 %. Sets pump off-delay.',
 '100uF 63V 105C': 'Panasonic EEU-FC1J101, radial 10 x 12.5 mm, 5 mm pitch.',
 '1000uF 25V 105C': 'Panasonic EEUFR1E102L, radial 10 x 25 mm, 5 mm pitch.',
 '2N7000': 'TO-92, leads formed to 2.5 mm pitch (S-G-D). Q1 switches the pump relay, Q2 senses the O call.',
 'Phoenix Contact 1935174 (3-pole 5.0 mm, centre unused)': 'Line terminal. Centre pole left empty so L1 and L2 sit 10 mm apart; its pin drops through an unplated hole.',
 'Molex 26-60-4060 (pins 2,4 pulled)': 'KK 396-style header. Pitch and pin pattern confirmed from photos; the maker is a best guess, so check the harness.',
 'Molex 26-60-4100 (pins 3,10 pulled)': 'KK 396-style header. Pitch and pin pattern confirmed from photos; the maker is a best guess, so check the harness.',
 'Molex 26-60-4100 (pin 7 pulled)': 'KK 396-style header. Pitch and pin pattern confirmed from photos; the maker is a best guess, so check the harness.',
 'Phoenix Contact 1935242 (10-pole 5.0 mm)': 'Thermostat strip.',
}
groups = collections.OrderedDict()
for c in COMPS: groups.setdefault(c['value'], []).append(c['ref'])
with open(f'{OUT}/bom.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Qty', 'References', 'Value / part', 'Notes'])
    for val, refs in groups.items(): w.writerow([len(refs), ' '.join(refs), val, NOTE.get(val, '')])
SRC = {}
for n in ('L1', 'L2', 'FANA', 'FANX', 'FANB', 'HI', 'MED', 'LO', 'PUMP', 'R', 'C', 'O', 'W2', 'H1', 'G1', 'G2', 'H2', 'Y', 'Y1', 'YSW', 'HTR', 'CR1IN'):
    SRC[n] = 'Carrier wiring diagram A07271'
SRC['L1'] += '; PL1-1 and PL3-6 from copper traced on original boards'
SRC['L2'] += '; PL1-3 from copper traced on original boards'
SRC['L2F'] = 'L2 after fuse F1 (rev C); PL3-1/-2 from copper traced on original boards'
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
