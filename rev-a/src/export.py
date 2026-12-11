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
    for stroke in font.render(s, size=size, x0=x, y0=y, rotation=rot, h_align=h, v_align=v):
        for a, b in zip(stroke, stroke[1:]): sl(a[0], a[1], b[0], b[1], w)

for c in COMPS:
    k = c['kind']
    if k == 'relay':
        srect(*c['rect'], w=0.2)
        lx, ly = c['label']; stext(lx, ly - 0.9, c['ref'], 1.6, 0.2)
        stext(lx, ly + 1.5, c['value'].replace('Finder ', '')[:5], 1.0, 0.12)
    elif k == 'conn':
        srect(*c['rect'], w=0.2); stext(*c['label'], c['ref'], 1.4, 0.18)
    elif k == 'to92':
        srect(*c['rect']); stext(*c['label'], c['ref'], 1.2)
        stext(26.0, 95.2, 'S', 0.9, 0.12); stext(28.5, 95.2, 'G', 0.9, 0.12); stext(31.0, 95.2, 'D', 0.9, 0.12)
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
stext(65.5, 21.1, 'L1', 1.3, 0.18); stext(75.5, 21.1, 'L2', 1.3, 0.18)
stext(20.4, 12.2, '1', 1.0, 0.13); stext(40.2, 12.2, '6', 1.0, 0.13)
for ref, y1, y10 in (('PL3', 28.5, 64.14), ('PL2', 83.1, 118.74)):
    stext(84.9, y1, '1', 1.0, 0.13, h='right'); stext(84.9, y10, '10', 1.0, 0.13, h='right')
stext(70.5, 4.6, 'LINE VOLTAGE 208/230 V', 1.2, 0.16)
stext(50.5, 64.4, 'FAN COIL RELAY BOARD', 1.6, 0.2, h='left')
stext(50.5, 67.0, 'FITS AS 0170307H23  REV A1  NOT OEM', 1.0, 0.13, h='left')
stext(50.5, 69.2, '24 VAC CLASS 2 BELOW THIS LINE', 1.0, 0.13, h='left')
# keep silk off the solder-mask openings
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from drc import pad_geom, seg_geom
openings = unary_union([pad_geom(p).buffer(0.25) for p in PADS] + [Point(h).buffer(HOLE_D / 2 + 0.3) for h in HOLES])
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
silk = Gerber('Legend,Top')
for (x1, y1, x2, y2, w) in SILK: silk.line(x1, y1, x2, y2, w)
edge = Gerber('Profile,NP')
for a, b in (((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))): edge.line(*a, *b, 0.1)
N = 'relayboard'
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
excellon(f'{FAB}/{N}-NPTH.drl', [(x, y, HOLE_D) for x, y in HOLES], False)

# ------------------------------------------------------------------ BOM / netlist / placement
NOTE = {
 'Finder 40.52.9.024.0000': 'DPDT 8 A, 24 VDC coil 900 ohm. Read from the relay labels.',
 'Finder 40.31.9.024.0000': 'SPDT, 3.5 mm pin pitch, 24 VDC coil. Read from the relay labels.',
 'Finder 55.13.9.024.0000': '3PDT 10 A, 24 VDC coil 600 ohm. Read from the relay label.',
 '1N4007': 'DO-41, 10 mm lead pitch. Type assumed (original marking not legible).',
 '56R 1W': 'Metal film 1 W, small body (2.5 x 6.5 mm), 10 mm pitch. Value designed.',
 '47R 1W': 'Metal film 1 W, small body, 10 mm pitch. Value designed.',
 '110k': '0.25 W 1 %. Sets pump on-delay. Value designed.',
 '91k': '0.25 W 1 %. Sets pump off-delay. Value designed.',
 '100uF 63V': 'Radial 8 x 11.5 mm, 3.5 mm pitch, 105 C. Value designed.',
 '220uF 63V': 'Radial 10 x 16 mm, 5 mm pitch, 105 C. Value designed.',
 '1000uF 25V': 'Radial 10 x 20 mm, 5 mm pitch, 105 C, low leakage. Value designed.',
 '2N7000': 'TO-92, leads formed to 2.5 mm pitch (S-G-D). Original is a metal-can part of unknown type.',
 '2-pole 10 mm PCB terminal block': '2 solder pins per pole, 5 mm apart. Footprint scaled from photo; confirm against the part.',
 '3.96 mm header, 6 way (2,4 omitted)': 'KK 396-style friction-lock header; pins 2 and 4 pulled. Pitch scaled from photo.',
 '3.96 mm header, 10 way (3,10 omitted)': 'KK 396-style header; pins 3 and 10 pulled.',
 '3.96 mm header, 10 way (7 omitted)': 'KK 396-style header; pin 7 pulled.',
 '10-pole 5.0 mm screw terminal': 'Thermostat strip, 5.0 mm pitch.',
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
SRC['L2'] += '; PL1-3 and PL3-1/-2 from copper traced on original boards'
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
