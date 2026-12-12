"""Rev D schematic, drawn with matplotlib. Net names and part values are read from design.py where possible."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from design import *
VAL = {c['ref']: c['value'] for c in COMPS}
def short(ref):
    v = VAL[ref]
    for a, b in ((' film', ''), (' X7R', ''), (' 50V', ''), (' 63V', ''), (' 5%', ''), (' 1%', ''), (' 0.6W', ''), (' 1W', ''), ('TE Schrack ', '')):
        v = v.replace(a, b)
    return v
fig, ax = plt.subplots(figsize=(17, 12.2), dpi=150)
K = '#1a1a1a'; HVc = '#b71c1c'; LVc = '#1e5aa8'
def wire(pts, c=K, lw=1.0): ax.plot([p[0] for p in pts], [p[1] for p in pts], c=c, lw=lw, solid_capstyle='round', zorder=2)
def dot(x, y, c=K): ax.add_patch(Circle((x, y), 0.28, fc=c, ec=c, zorder=3))
def T(x, y, s, size=6.2, ha='center', va='center', c=K, w='normal', rot=0): ax.text(x, y, s, fontsize=size, ha=ha, va=va, color=c, weight=w, rotation=rot, zorder=5)
def term(x, y, s, side='l', c=K):
    ax.add_patch(Circle((x, y), 0.45, fc='w', ec=c, lw=1.0, zorder=4))
    T(x + (-0.9 if side == 'l' else 0.9), y, s, 6.0, ha='right' if side == 'l' else 'left', c=c, w='bold')
def res(x, y, ref, horiz=True, c=K, val=None, dy=1.5):
    v = val or short(ref)
    if horiz:
        ax.add_patch(Rectangle((x - 1.5, y - 0.55), 3.0, 1.1, fc='w', ec=c, lw=1.0, zorder=4)); T(x, y + dy, f'{ref} {v}', 5.6)
    else:
        ax.add_patch(Rectangle((x - 0.55, y - 1.5), 1.1, 3.0, fc='w', ec=c, lw=1.0, zorder=4)); T(x + 1.0, y, f'{ref}\n{v}', 5.6, ha='left')
def dio(x, y, ref, d='r', c=K, lab=True, kind=''):
    """d = direction of conduction: r, l, u, d"""
    s = 0.75
    if d in 'rl':
        k = 1 if d == 'r' else -1
        ax.add_patch(Polygon([(x - k * s, y + s), (x - k * s, y - s), (x + k * s, y)], fc='w', ec=c, lw=1.0, zorder=4)); wire([(x + k * s, y - s), (x + k * s, y + s)], c, 1.2)
        if lab: T(x, y + 1.5, ref, 5.6)
    else:
        k = 1 if d == 'u' else -1
        ax.add_patch(Polygon([(x - s, y - k * s), (x + s, y - k * s), (x, y + k * s)], fc='w', ec=c, lw=1.0, zorder=4)); wire([(x - s, y + k * s), (x + s, y + k * s)], c, 1.2)
        if lab: T(x + 1.1, y, ref, 5.6, ha='left')
    if kind == 'led':
        for o in (0.2, 0.8): ax.annotate('', xy=(x + 1.5 + o * 0.6, y + 1.3 - o * 0.2), xytext=(x + 0.8 + o * 0.6, y + 0.6 - o * 0.2), arrowprops=dict(arrowstyle='->', lw=0.6, color=c))
def cap(x, y, ref, horiz=False, c=K, val=None):
    v = val or short(ref)
    if horiz:
        wire([(x - 0.25, y - 0.8), (x - 0.25, y + 0.8)], c, 1.4); wire([(x + 0.25, y - 0.8), (x + 0.25, y + 0.8)], c, 1.4); T(x, y + 1.6, f'{ref} {v}', 5.6)
    else:
        wire([(x - 0.8, y + 0.25), (x + 0.8, y + 0.25)], c, 1.4); wire([(x - 0.8, y - 0.25), (x + 0.8, y - 0.25)], c, 1.4); T(x + 1.1, y, f'{ref}\n{v}', 5.6, ha='left')
def coil(x, y, ref): ax.add_patch(Rectangle((x - 1.0, y - 1.6), 2.0, 3.2, fc='#eef3fb', ec=K, lw=1.0, zorder=4)); T(x, y, ref, 5.6, rot=90, w='bold')
def contact(x, y, name, pins, c=K, closed=False, L=4.0):
    """horizontal contact from x to x+L, drawn in the de-energised state. closed=True draws an NC contact."""
    ax.add_patch(Circle((x + 0.9, y), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); ax.add_patch(Circle((x + L - 0.9, y), 0.22, fc='w', ec=c, lw=0.9, zorder=4))
    wire([(x, y), (x + 0.7, y)], c); wire([(x + L - 0.7, y), (x + L, y)], c)
    wire([(x + 1.1, y), (x + L - 1.0, y + (0.15 if closed else 1.0))], c, 1.3)
    T(x + L / 2, y + 1.7, name, 5.8, w='bold', c=c); T(x + L / 2, y - 1.0, pins, 4.8, c='#555')
def box(x0, y0, x1, y1, title, fc='#fafafa'):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec='#888', lw=0.8, ls=(0, (4, 3)), zorder=0)); T(x0 + 0.8, y1 - 1.3, title, 7.6, ha='left', w='bold', c='#333')
def gnd(x, y): wire([(x, y), (x, y - 0.8)]); wire([(x - 0.8, y - 0.8), (x + 0.8, y - 0.8)], lw=1.4); T(x, y - 1.7, 'C', 5.6, w='bold', c=LVc)
def lbl(x, y, s, ha='left', c=LVc): T(x, y, s, 5.8, ha=ha, c=c, w='bold')

# =============================================================== A: line side
box(1, 62, 104, 121, 'LINE VOLTAGE  (208/230 V, both legs fused on the board)', '#fff6f4')
c = HVc
term(5, 112, 'TB1 L1', c=c); term(5, 70, 'TB1 L2', c=c)
wire([(5.45, 112), (9, 112)], c); ax.add_patch(Rectangle((9, 111.2), 5, 1.6, fc='w', ec=c, lw=1.0, zorder=4)); T(11.5, 113.8, 'F2 T6.3A', 5.8); wire([(14, 112), (98, 112)], c, 1.4); T(17, 113.2, 'L1F', 6, c=c, w='bold', ha='left')
wire([(5.45, 70), (9, 70)], c); ax.add_patch(Rectangle((9, 69.2), 5, 1.6, fc='w', ec=c, lw=1.0, zorder=4)); T(11.5, 67.8, 'F1 T6.3A', 5.8); wire([(14, 70), (98, 70)], c, 1.4); T(17, 68.6, 'L2F', 6, c=c, w='bold', ha='left')
# varistor
wire([(22, 112), (22, 93)], c); wire([(22, 89), (22, 70)], c); ax.add_patch(Rectangle((21.2, 89), 1.6, 4, fc='w', ec=c, lw=1.0, zorder=4)); wire([(20.6, 89.6), (23.4, 92.4)], c, 0.8); dot(22, 112, c); dot(22, 70, c)
T(23.6, 91, 'RV1\n300 VAC, with\nthermal fuse', 5.6, ha='left')
# transformer plug
wire([(31, 112), (31, 104)], c); dot(31, 112, c); term(31, 103.5, '', c=c); T(31, 101.6, 'PL1-1', 6, w='bold', c=c)
wire([(31, 70), (31, 78)], c); dot(31, 70, c); term(31, 78.5, '', c=c); T(31, 80.4, 'PL1-3', 6, w='bold', c=c)
T(32.5, 91, 'to transformer\nprimary', 5.6, c='#555', ha='left')
# fan chain
dot(40, 112, c); wire([(40, 112), (40, 104), (42, 104)], c)
contact(42, 104, 'DR', '11 - 12 (NC)', c, closed=True); wire([(46, 104), (50, 104)], c); T(48, 105.1, 'FANA', 5.6, c=c)
# FR1 changeover
ax.add_patch(Circle((50.5, 104), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); wire([(50.7, 104), (54.3, 106.8)], c, 1.3)
ax.add_patch(Circle((54.6, 107), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); ax.add_patch(Circle((54.6, 101), 0.22, fc='w', ec=c, lw=0.9, zorder=4))
T(52.5, 109.2, 'FR1', 5.8, w='bold', c=c); T(57, 98.4, 'COM 11/21, NC 12/22 (up), NO 14/24', 4.6, c='#555', ha='right')
wire([(54.8, 107), (62, 107)], c); T(58, 108.1, 'FANX', 5.6, c=c); wire([(54.8, 101), (58, 101), (58, 92), (62, 92)], c); T(60, 93.1, 'FANB', 5.6, c=c)
# FR2 pole X
ax.add_patch(Circle((62.5, 107), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); wire([(62.7, 107), (66.3, 109.3)], c, 1.3)
ax.add_patch(Circle((66.6, 109.5), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); ax.add_patch(Circle((66.6, 104.5), 0.22, fc='w', ec=c, lw=0.9, zorder=4))
T(64.5, 111.0, 'FR2 a', 5.8, w='bold', c=c); T(69.3, 109.5, '22 n.c.', 4.6, c='#555', ha='left'); T(64.3, 103.0, '21 / 24', 4.6, c='#555')
wire([(66.8, 104.5), (88, 104.5)], c); term(88.5, 104.5, 'PL3-7  HIGH', 'r', c)
# FR2 pole B
ax.add_patch(Circle((62.5, 92), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); wire([(62.7, 92), (66.3, 94.3)], c, 1.3)
ax.add_patch(Circle((66.6, 94.5), 0.22, fc='w', ec=c, lw=0.9, zorder=4)); ax.add_patch(Circle((66.6, 89.5), 0.22, fc='w', ec=c, lw=0.9, zorder=4))
T(64.5, 96.0, 'FR2 b', 5.8, w='bold', c=c); T(64.3, 88.0, '11 / 12 up / 14 down', 4.6, c='#555')
wire([(66.8, 94.5), (88, 94.5)], c); term(88.5, 94.5, 'PL3-9  LOW', 'r', c); wire([(66.8, 89.5), (80, 89.5), (80, 99.5), (88, 99.5)], c); term(88.5, 99.5, 'PL3-8  MED', 'r', c)
# pump
dot(74, 112, c); wire([(74, 112), (74, 116.5), (76, 116.5)], c); contact(76, 116.5, 'PDR', '11/21 - 14/24 (NO)', c); wire([(80, 116.5), (88, 116.5)], c); term(88.5, 116.5, 'PL3-4  PUMP', 'r', c)
dot(82, 116.5, c); wire([(82, 116.5), (82, 119.0), (84.5, 119.0)], c); res(86, 119.0, 'R21', True, c, '100R', dy=-1.4); wire([(87.5, 119.0), (91.75, 119.0)], c); cap(92, 119.0, 'C20', True, c, '47n X2'); wire([(92.25, 119.0), (95, 119.0)], c); T(95.5, 119.0, 'L2F', 6, c=c, w='bold', ha='left'); T(89.6, 119.9, 'SNB', 4.8, c=c)
term(98.5, 112, 'PL3-6', 'r', c); term(98.5, 70, 'PL3-1, -2', 'r', c)
T(36, 84.5, 'Relay contacts are drawn with every coil off.\nCarrier chart: fan LOW on G1, HIGH on G2,\nMED on G1+G2. DR opens the fan feed in defrost.', 5.6, ha='left', va='top', c='#444')
T(6, 64, 'T6.3A is an assumption (the 3.96 mm header pins are 7 A parts). Fit a smaller time-lag value if the unit nameplate allows.', 5.6, ha='left', c='#444')

# =============================================================== B: 24 V input
box(106, 88, 169, 121, '24 V INPUT', '#f3f7fd')
term(110, 112, 'PL1-6', c=LVc); wire([(110.45, 112), (115, 112)], LVc); ax.add_patch(Rectangle((115, 111.2), 5, 1.6, fc='w', ec=LVc, lw=1.0, zorder=4)); T(117.5, 113.9, 'F3 PTC 1.6 A', 5.8)
wire([(120, 112), (160, 112)], LVc, 1.4); lbl(161, 112, 'R  (24 VAC)'); T(112.6, 113.2, 'RIN', 5.2, c=LVc)
term(110, 94, 'PL1-5', c=LVc); wire([(110.45, 94), (160, 94)], LVc, 1.4); lbl(161, 94, 'C  (common)')
wire([(127, 112), (127, 104.6)], LVc); wire([(127, 101.4), (127, 94)], LVc); dot(127, 112, LVc); dot(127, 94, LVc)
ax.add_patch(Polygon([(126.2, 104.6), (127.8, 104.6), (127, 103)], fc='w', ec=K, lw=1.0, zorder=4)); ax.add_patch(Polygon([(126.2, 101.4), (127.8, 101.4), (127, 103)], fc='w', ec=K, lw=1.0, zorder=4))
T(128.4, 103, 'TVS1\nP6KE51CA', 5.6, ha='left')
dot(140, 112, LVc); wire([(140, 112), (140, 109.6)], LVc); dio(140, 108.8, 'D9', 'd'); wire([(140, 108), (140, 106.4)], LVc); res(140, 104.9, 'R19', False); wire([(140, 103.4), (140, 100.4)], LVc)
dio(140, 99.6, 'LD7', 'd', kind='led', lab=False); T(141.9, 97.6, 'LD7 green "24V"', 5.6, ha='left'); wire([(140, 98.8), (140, 94)], LVc); dot(140, 94, LVc)
T(107, 90, 'Lamp on means: line present, F1, F2, transformer and F3 all good.', 5.6, ha='left', c='#444')

# =============================================================== C: coil supply (typical)
box(106, 62, 169, 86.5, 'COIL SUPPLY, five alike  (pump relay differs, see below)', '#f3f7fd')
lbl(108, 80, 'IN', 'left'); wire([(110, 80), (112, 80)], LVc); res(113.5, 80, 'Rs', True, val='68R 1W'); wire([(115, 80), (121, 80)], LVc); lbl(108, 68, 'RET', 'left'); wire([(111, 68), (121, 68)], LVc)
# bridge
for (x, y, d) in ((124, 77, 'u'), (130, 77, 'u'), (124, 71, 'u'), (130, 71, 'u')): dio(x, y, '', d, lab=False)
wire([(124, 77.8), (124, 83), (130, 83), (130, 77.8)], K); wire([(124, 70.2), (124, 65.5), (130, 65.5), (130, 70.2)], K)
wire([(124, 71.8), (124, 76.2)]); wire([(130, 71.8), (130, 76.2)]); wire([(121, 80), (121, 74), (124, 74)], LVc); dot(124, 74); wire([(121, 68), (122, 68), (122, 72.9), (128.6, 72.9), (130, 74)], LVc); dot(130, 74)
T(127, 84.3, 'Db   Dc', 5.2); T(127, 64.2, 'Da   Dd', 5.2)
wire([(130, 83), (150, 83)]); wire([(130, 65.5), (150, 65.5)]); T(146, 84.2, '+', 7); T(146, 64.2, '-', 7)
cap(136, 74.2, 'Cf', False, val='10 uF film'); wire([(136, 83), (136, 74.45)]); wire([(136, 73.95), (136, 65.5)]); dot(136, 83); dot(136, 65.5)
coil(144, 74.2, 'coil 1440R'); wire([(144, 83), (144, 75.8)]); wire([(144, 72.6), (144, 65.5)]); dot(144, 83); dot(144, 65.5)
wire([(150, 83), (150, 80.2)]); res(150, 78.5, 'Rl', False, val='10k'); wire([(150, 77), (150, 73.2)]); dio(150, 72.4, 'LD', 'd', kind='led', lab=False); wire([(150, 71.6), (150, 65.5)]); T(151.7, 70.6, 'lamp', 5.4, ha='left')
rows = [('relay', 'IN', 'RET', 'Rs', 'Da-Dd', 'Cf', 'lamp'), ('DR', 'W2', 'C', 'R4', 'D11-14', 'C3', 'LD1/R13'), ('CR2', 'H1', 'C', 'R5', 'D21-24', 'C4', 'LD3/R15'),
        ('FR1', 'G1', 'FRET', 'R6', 'D31-34', 'C5', 'LD2/R14'), ('FR2', 'G2', 'FRET', 'R7', 'D41-44', 'C6', 'LD4/R16'), ('CR1', 'CR1IN', 'C', 'R8', 'D51-54', 'C7', 'LD6/R18')]
for i, r in enumerate(rows):
    for j, s in enumerate(r): T(155.6 + [0, 2.6, 5.2, 7.4, 9.9, 0, 0][j] if j < 5 else 155.6, 0, '', 1)
tx = [156.2, 159.6, 163.4, 166.6]
for i, r in enumerate(rows):
    for j, s in enumerate((r[0], r[1], r[2], r[3])): T(tx[j], 83.2 - 2.0 * i, s, 5.2, w='bold' if i == 0 else 'normal')
T(156, 70.4, 'bridge, capacitor, lamp:', 4.9, ha='left', c='#444')
for i, r in enumerate(rows[1:]): T(156, 68.9 - 1.25 * i, f'{r[0]}: {r[4]}, {r[5]}, {r[6]}', 4.6, ha='left', c='#444')

# =============================================================== D: 24 V control contacts
box(1, 36, 62, 60.5, '24 V CONTROL CONTACTS  (to plug PL2 and thermostat strip TB2)', '#f3f7fd')
c = LVc
term(5, 54, 'TB2 Y, PL2-4', 'r', c); wire([(17, 54), (20, 54)], c); contact(20, 54, 'CR2', '21 - 24', c); wire([(24, 54), (27, 54)], c); T(29, 55.1, 'YSW', 5.6, c=c); term(27.5, 54, '', c=c); T(27.5, 52.0, 'PL2-5', 5.6, w='bold', c=c)
wire([(27.95, 54), (33, 54)], c); contact(33, 54, 'CR1', '14 - 11', c); wire([(37, 54), (40, 54)], c); term(40.5, 54, 'TB2 Y1', 'r', c)
term(5, 47, 'R', 'r', c); wire([(8, 47), (20, 47)], c); contact(20, 47, 'CR2', '11 - 14', c); wire([(24, 47), (27, 47)], c); term(27.5, 47, '', c=c); T(27.5, 45.0, 'PL2-2', 5.6, w='bold', c=c); T(31.5, 48.1, 'CR1IN', 5.6, c=c); wire([(27.95, 47), (36, 47)], c); T(36.6, 47, 'to CR1 coil supply', 5.4, ha='left', c='#444')
term(5, 40, 'PL2-8 HTR', 'r', c); wire([(15, 40), (20, 40)], c); contact(20, 40, 'DR', '21 - 22 (NC)', c, closed=True); wire([(24, 40), (27, 40)], c); term(27.5, 40, 'TB2 H2', 'r', c)
term(44, 40, 'FRET', 'r', c); wire([(49, 40), (51, 40)], c); contact(51, 40, 'CR1', '21 - 24', c); wire([(55, 40), (57, 40)], c); lbl(57.5, 40, 'C')
T(44, 44.5, 'return of the FR1 and FR2\ncoil supplies', 5.2, ha='left', c='#444')
T(44, 58, 'PL2-1, PL2-10 = C     PL2-3 = R', 5.6, ha='left', c=c, w='bold')

# =============================================================== E: pump delay
box(1, 1, 169, 34.5, 'PUMP RELAY SUPPLY, 12 V SUPPLY AND CALL SENSE  (ground is C, so a meter with its black lead on TB2 C reads every node)', '#f3f7fd')
lbl(3, 29, 'R'); wire([(5, 29), (7, 29)], c); dio(8, 29, 'D1', 'r'); wire([(8.8, 29), (10.5, 29)], c); res(12, 29, 'R3'); wire([(13.5, 29), (44, 29)], K, 1.3); T(17.5, 30.2, 'PDRP', 5.6, c=c, w='bold')
for i, (x, ref) in enumerate(((19, 'C1'), (24, 'C11'), (29, 'C12'))):
    dot(x, 29); wire([(x, 29), (x, 22.25)]); cap(x, 22, ref, val='10u film'); wire([(x, 21.75), (x, 17)]); gnd(x, 17)
dot(35, 29); wire([(35, 29), (35, 25.6)]); coil(35, 24, 'PDR'); wire([(35, 22.4), (35, 17)]); T(36.6, 18.2, 'PDRD', 5.2, c=c, ha='left')
dot(39.5, 29); wire([(39.5, 29), (39.5, 24.8)]); dio(39.5, 24, 'D3', 'u'); wire([(39.5, 23.2), (39.5, 19), (35, 19)]); dot(35, 19)
dot(44, 29); wire([(44, 29), (44, 27.1)]); res(44, 25.6, 'R17', False); wire([(44, 24.1), (44, 22.3)]); dio(44, 21.5, 'LD5', 'd', kind='led', lab=False); T(45.6, 19.8, 'LD5 "PUMP"', 5.4, ha='left'); wire([(44, 20.7), (44, 19), (39.5, 19)]); dot(39.5, 19)
# Q1
wire([(35, 17), (35, 14.6)]); wire([(35, 11.4), (35, 9)]); gnd(35, 9); ax.add_patch(Rectangle((34.0, 11.4), 2.0, 3.2, fc='w', ec=K, lw=1.0, zorder=4)); T(35, 13, 'Q1', 5.4, rot=90); T(36.4, 13, '2N7000', 5.2, ha='left')
wire([(34, 13), (29, 13)]); T(31.7, 12.0, 'GATE', 5.2, c=c)
res(27.5, 13, 'R25', dy=1.6); wire([(26, 13), (22, 13)]); lbl(21.6, 13, 'PQ', 'right'); dot(29, 13); wire([(29, 13), (29, 7.5)]); res(29, 6, 'R12', False); wire([(29, 4.5), (29, 3.4), (33, 3.4)]); lbl(33.3, 3.4, 'VDD')
T(8, 5.5, 'R12 pulls the gate up:\nif U3 is missing or dead\nthe pump runs.', 5.4, ha='left', c='#444')
# 12 V supply
dot(50.5, 29); wire([(44, 29), (50.5, 29), (52, 29)], K, 1.3); res(53.5, 29, 'R9'); wire([(55, 29), (63, 29)]); lbl(63.4, 29, 'VDD +12 V'); term(59, 31.4, 'TP3', 'r')
dot(57, 29); wire([(57, 29), (57, 24.8)]); dio(57, 24, 'DZ1', 'u'); T(58.3, 22.4, '12 V', 5.2, ha='left'); wire([(57, 23.2), (57, 17)]); gnd(57, 17)
dot(61.5, 29); wire([(61.5, 29), (61.5, 22.25)]); cap(61.5, 22, 'C16'); wire([(61.5, 21.75), (61.5, 17)]); gnd(61.5, 17)
T(48, 10.5, 'C8, C10, C14 100 nF:\nVDD to C at U1, U3, U2', 5.4, ha='left', c='#444')
# O sense
x0 = 78
term(x0, 29, 'TB2 O', c=c); wire([(x0 + .45, 29), (x0 + 3, 29)], c); dio(x0 + 4, 29, 'D2', 'r'); wire([(x0 + 4.8, 29), (x0 + 12, 29)], c); T(x0 + 8, 30.1, 'OPK', 5.2, c=c)
dot(x0 + 7, 29, c); wire([(x0 + 7, 29), (x0 + 7, 22.25)], c); cap(x0 + 7, 22, 'C9'); wire([(x0 + 7, 21.75), (x0 + 7, 17)], c); gnd(x0 + 7, 17)
res(x0 + 13.5, 29, 'R10'); wire([(x0 + 15, 29), (x0 + 19, 29), (x0 + 19, 22), (x0 + 21, 22)], c); T(x0 + 17.4, 30.1, 'OG', 5.2, c=c); dot(x0 + 19, 26, c); wire([(x0 + 19, 26), (x0 + 15, 26), (x0 + 15, 24.5)], c); res(x0 + 15, 23, 'R11', False); wire([(x0 + 15, 21.5), (x0 + 15, 17)], c); gnd(x0 + 15, 17)
ax.add_patch(Rectangle((x0 + 21, 20.4), 2.2, 3.2, fc='w', ec=K, lw=1.0, zorder=4)); T(x0 + 22.1, 22, 'Q2', 5.4, rot=90); wire([(x0 + 22.1, 20.4), (x0 + 22.1, 17)]); gnd(x0 + 22.1, 17); T(x0 + 23.6, 21.2, '2N7000', 5.2, ha='left')
wire([(x0 + 22.1, 23.6), (x0 + 22.1, 26.5), (x0 + 30, 26.5)], c); T(x0 + 29.5, 25.3, 'NO  (low = call)', 5.2, c=c); dot(x0 + 26, 26.5, c); wire([(x0 + 26, 26.5), (x0 + 26, 28.6)], c); res(x0 + 26, 30.1, 'R26', False); wire([(x0 + 26, 31.6), (x0 + 26, 32.6)], c); lbl(x0 + 26.6, 32.9, 'VDD')
# gate U3a and hand-off to the logic panel
def nand(x, y, ref, pins):
    ax.add_patch(Rectangle((x, y - 1.8), 3.4, 3.6, fc='#eef3fb', ec=K, lw=1.0, zorder=4)); ax.add_patch(Circle((x + 3.75, y), 0.35, fc='w', ec=K, lw=1.0, zorder=4)); T(x + 1.7, y, '&', 7); T(x + 1.7, y + 2.7, ref, 5.2); T(x + 1.7, y - 2.7, pins, 4.8, c='#555')
gx = x0 + 34
wire([(x0 + 30, 26.5), (gx, 26.5)], c); nand(gx, 26.5, 'U3a  CD4093B', '1,2 > 3'); wire([(gx + 4.1, 26.5), (gx + 12, 26.5)], c); T(gx + 8, 27.6, 'OC  (high = call)', 5.2, c=c)
dot(gx + 6, 26.5, c); wire([(gx + 6, 26.5), (gx + 6, 20)], c); res(gx + 6, 18.5, 'R20', False); wire([(gx + 6, 17), (gx + 6, 14.3)], c); dio(gx + 6, 13.5, 'LD8', 'd', kind='led', lab=False); T(gx + 7.8, 11.6, 'LD8 yellow "CALL"', 5.4, ha='left'); wire([(gx + 6, 12.7), (gx + 6, 9)], c); gnd(gx + 6, 9)
T(x0 + 26.5, 21.6, 'NO and OC go to\nthe delay logic', 5.4, ha='left', va='top', c='#444')
T(gx + 16, 31.5, 'Reading the lamps:\nCALL on, PUMP off: on delay running (about 30 s)\nCALL off, PUMP on: off delay running (about 100 s)\n24V off: check F1, F2, transformer, then F3 (cools and resets)\nA relay lamp shows voltage on that coil, not that the contact closed.', 5.6, ha='left', va='top', c='#333')

# =============================================================== F: delay logic
box(64, 36, 169, 60.5, 'PUMP DELAY LOGIC  (two counter-timers and a set/reset latch, no timing electrolytic)', '#f3f7fd')
def tmr(x, y, ref, parts, t):
    ax.add_patch(Rectangle((x, y - 4), 16, 8, fc='#eef3fb', ec=K, lw=1.0, zorder=4)); T(x + 8, y + 2.5, f'{ref}  CD4541B', 5.8, w='bold'); T(x + 8, y + 0.6, t, 5.6)
    T(x + 8, y - 1.3, parts, 4.9, c='#444'); T(x + 0.5, y - 3.0, '6 MR', 5.0, ha='left'); T(x + 15.5, y - 3.0, 'Q 8', 5.0, ha='right')
ux = 76
tmr(ux, 53, 'U1', 'R1 39k, C2 10n, R2 82k', 'on delay 29 s'); tmr(ux, 42, 'U2', 'R22 130k, C13 10n, R23 270k', 'off delay 98 s')
lbl(66, 50, 'NO'); wire([(69, 50), (ux, 50)], c); T(72.5, 51.0, 'counts while low', 4.6, c='#555')
lbl(66, 39, 'OC'); wire([(69, 39), (ux, 39)], c); T(72.5, 40.0, 'counts while low', 4.6, c='#555')
wire([(ux + 16, 50), (ux + 19, 50)], c); T(ux + 17.5, 51.1, 'NS', 5.2, c=c); res(ux + 20.5, 50, 'R24', dy=1.7); wire([(ux + 22, 50), (ux + 30, 50)], c); T(ux + 27.2, 51.1, 'NSP', 5.2, c=c)
dot(ux + 25, 50, c); wire([(ux + 25, 50), (ux + 25, 46.25)], c); cap(ux + 25, 46, 'C15'); wire([(ux + 25, 45.75), (ux + 25, 43.6)], c); gnd(ux + 25, 43.6)
lx = ux + 30
nand(lx, 49, 'U3b', '5,6 > 4'); nand(lx, 40, 'U3c', '8,9 > 10')
wire([(ux + 16, 39), (lx, 39)], c); T(ux + 18, 37.9, 'NR', 5.2, c=c)
wire([(lx + 4.1, 49), (lx + 14, 49)], c); T(lx + 9, 50.1, 'PQ  (high = pump)', 5.2, c=c); term(lx + 14.4, 49, 'TP5 and R25, to Q1', 'r', c)
dot(lx + 5.6, 49, c); wire([(lx + 5.6, 49), (lx + 5.6, 46.6), (lx - 1.6, 43.4), (lx - 1.6, 41), (lx, 41)], c)
wire([(lx + 4.1, 40), (lx + 7.2, 40), (lx + 7.2, 43.4), (lx - 3.0, 46.6), (lx - 3.0, 48), (lx, 48)], c); T(lx + 7.8, 40, 'NPQ', 5.2, c=c, ha='left')
T(lx + 26, 58, 'Both timers: pins 5, 7, 10 to C; 9, 12, 14 to VDD; pin 13 = TESTB.\nR27 100k pulls TESTB up (normal: 29 s and 98 s).\nJP1 fitted pulls TESTB to C: delays become 0.1 s and 0.4 s,\nso the whole sequence can be watched on the lamps.\nC15 holds NSP low at power-up: the pump relay starts ON\nand drops out after one off delay.\nA call shorter than the on delay never starts the pump.\nFourth gate of U3 unused (pins 12, 13 to VDD).', 5.4, ha='left', va='top', c='#333')

ax.set_xlim(0, 170); ax.set_ylim(0, 124); ax.axis('off')
T(1, 122.7, 'Fan coil relay board, rev D. Functional replacement for Carrier / Delchi 0170307H23. Reproduction, not an OEM part, never built or tested.', 8.6, ha='left', w='bold')
fig.savefig('out/schematic.png', bbox_inches='tight', pad_inches=0.15); fig.savefig('out/schematic.pdf', bbox_inches='tight', pad_inches=0.15)
print('ok')
