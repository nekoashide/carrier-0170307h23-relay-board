import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch

K = '#1a1a1a'; D = '#0b5cad'; M = '#b3261e'; G = '#6b6b6b'
fig, ax = plt.subplots(figsize=(17, 11.4), dpi=150)
LW = 1.1
def wire(*pts, c=K, ls='-', lw=LW):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; ax.plot(xs, ys, c=c, lw=lw, ls=ls, solid_capstyle='round', zorder=2)
def dot(x, y, c=K): ax.add_patch(Circle((x, y), 0.42, fc=c, ec=c, zorder=4))
def term(x, y, label, c=K, w=7.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 1.5), w, 3.0, boxstyle='round,pad=0.05,rounding_size=0.5', fc='white', ec=c, lw=1.2, zorder=5))
    ax.text(x, y, label, ha='center', va='center', fontsize=8.5, color=c, zorder=6, fontweight='bold')
def pin(x, y, label, sub=None, c=K):
    ax.plot([x - 0.8, x, x - 0.8], [y - 1.0, y, y + 1.0], c=c, lw=1.1, zorder=5)
    ax.plot([x + 0.2, x + 1.0, x + 0.2], [y - 1.0, y, y + 1.0], c=c, lw=1.1, zorder=5)
    ax.text(x, y - 1.7, label, ha='center', va='bottom', fontsize=7.5, color=c)
    if sub: ax.text(x, y + 1.6, sub, ha='center', va='top', fontsize=6.8, color=G, style='italic')
def contact(x, y, label, nc=False, c=K, below=False):
    ax.add_patch(Rectangle((x - 0.75, y - 1.4), 1.5, 2.8, fc='white', ec='none', zorder=3))
    ax.plot([x - 0.75, x - 0.75], [y - 1.4, y + 1.4], c=c, lw=1.5, zorder=4)
    ax.plot([x + 0.75, x + 0.75], [y - 1.4, y + 1.4], c=c, lw=1.5, zorder=4)
    if nc: ax.plot([x - 1.6, x + 1.6], [y + 1.6, y - 1.6], c=c, lw=1.2, zorder=4)
    ax.text(x, y + 2.0 if below else y - 2.0, label + (' (NC)' if nc else ' (NO)'), ha='center', va='top' if below else 'bottom', fontsize=7.5, color=c)
def diode(x, y, ref):
    ax.add_patch(Polygon([(x - 1.1, y - 1.1), (x - 1.1, y + 1.1), (x + 1.0, y)], fc=K, ec=K, zorder=4))
    ax.plot([x + 1.0, x + 1.0], [y - 1.1, y + 1.1], c=K, lw=1.6, zorder=4)
    ax.text(x, y - 1.7, ref, ha='center', va='bottom', fontsize=7.5, color=K)
def res(x, y, ref, val):
    ax.add_patch(Rectangle((x - 2.2, y - 0.9), 4.4, 1.8, fc='white', ec=K, lw=1.1, zorder=4))
    ax.text(x, y - 1.5, ref, ha='center', va='bottom', fontsize=7.5, color=K)
    ax.text(x, y, val, ha='center', va='center', fontsize=7, color=D, zorder=5, fontweight='bold')
def coil(x, y, ref):
    ax.add_patch(Circle((x, y), 2.1, fc='#fff7e0', ec=K, lw=1.3, zorder=4))
    ax.text(x, y, ref, ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
def gnd(x, y, lab='C'):
    ax.add_patch(Polygon([(x - 0.9, y), (x + 0.9, y), (x, y + 1.1)], fc='white', ec=K, lw=1.0, zorder=4))
    ax.text(x + 1.2, y + 0.5, lab, fontsize=6.8, va='center', color=G)
def cap(x, y, ref, val, ret='C'):
    dot(x, y); wire((x, y), (x, y + 1.7))
    ax.plot([x - 1.1, x + 1.1], [y + 1.7, y + 1.7], c=K, lw=1.6, zorder=4)
    ax.plot([x - 1.1, x + 1.1], [y + 2.4, y + 2.4], c=K, lw=1.6, zorder=4)
    wire((x, y + 2.4), (x, y + 3.5)); gnd(x, y + 3.5, ret)
    ax.text(x - 1.5, y + 2.05, ref, ha='right', va='center', fontsize=7.2)
    ax.text(x - 1.5, y + 3.35, val, ha='right', va='center', fontsize=6.8, color=D, fontweight='bold')

XR, XC = 13.0, 96.0
ax.text(-1, -5.2, '24 VAC control  (class 2 side)', fontsize=12, fontweight='bold')
ax.text(112, -5.2, 'Line voltage  (208/230 V side)', fontsize=12, fontweight='bold', color=M)
# rails
wire((XR, 2), (XR, 22)); wire((XC, 2), (XC, 62))
ax.text(XC, 0.8, 'C', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.text(XC + 1.2, 3.4, 'TB2-C\nPL1-5\nPL2-1\nPL2-10', fontsize=6.8, va='top', color=G)
term(4.5, 2, 'TB2-R'); wire((8.25, 2), (XR, 2)); ax.text(XR + 0.8, 0.9, 'R  (also PL1-6: 24 V from fused transformer)', fontsize=6.8, color=G, va='bottom')

def drive(y, x0, dref, rref, rval, cref, cval, kref, ret='C', xend=None):
    wire((x0, y), (XC if xend is None else xend, y)); diode(58, y, dref); res(66, y, rref, rval); cap(74, y, cref, cval, ret); coil(85, y, kref)

# rung 1: CR1 through condensate switch, bypassed by CR2
y = 8
wire((XR, y), (22, y)); dot(XR, y); pin(23, y, 'PL2-3'); wire((24.2, y), (39.8, y), c=G, ls=(0, (4, 3)))
ax.text(32, y + 0.9, 'condensate switch or\nfactory jumper (off board)', ha='center', va='top', fontsize=6.8, color=G, style='italic')
pin(41, y, 'PL2-2'); wire((42.2, y), (50, y)); dot(50, y); drive(y, 50, 'D8', 'R8', '110R', 'C7', '100u', 'CR1')
wire((XR, 15), (27, 15)); dot(XR, 15); contact(30, 15, 'CR2'); wire((30.75, 15), (50, 15), (50, y)); wire((27, 15), (29.25, 15))
# rung 2: pump delay
y = 22
wire((XR, y), (33, y)); diode(22, y, 'D1'); res(29.5, y, 'R3', '110R'); wire((31.7, y), (62, y)); cap(38, y, 'C1', '100u'); coil(50, y, 'PDR')
wire((45, y), (45, y - 3.6), (55, y - 3.6), (55, y)); dot(45, y); dot(55, y)
ax.add_patch(Polygon([(51.0, y - 4.6), (51.0, y - 2.6), (49.0, y - 3.6)], fc=K, ec=K, zorder=4)); ax.plot([49.0, 49.0], [y - 4.7, y - 2.5], c=K, lw=1.6, zorder=4)
ax.text(50, y - 5.0, 'D3', ha='center', va='bottom', fontsize=7.5)
ax.add_patch(Rectangle((62, y - 2.2), 7, 4.4, fc='white', ec=K, lw=1.2, zorder=4)); ax.text(65.5, y - 0.6, 'Q1', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
ax.text(65.5, y + 1.1, '2N7000', ha='center', va='center', fontsize=6.8, color=D, zorder=5, fontweight='bold')
ax.text(62.6, y - 1.5, 'D', fontsize=6.2, zorder=5, color=G); ax.text(68.4, y - 1.5, 'S', fontsize=6.2, ha='right', zorder=5, color=G); ax.text(65.5, y + 2.0, 'G', fontsize=6.2, ha='center', va='top', zorder=5, color=G)
wire((69, y), (XC, y))
yg = 31
term(4.5, yg, 'TB2-O'); wire((8.25, yg), (65.5, yg), (65.5, y + 2.2)); diode(22, yg, 'D2'); res(29.5, yg, 'R1', '110k'); cap(38, yg, 'C2', '1000u')
dot(46, yg); wire((46, yg), (46, yg + 1.0)); ax.add_patch(Rectangle((45.1, yg + 1.0), 1.8, 3.6, fc='white', ec=K, lw=1.1, zorder=4)); wire((46, yg + 4.6), (46, yg + 5.2)); gnd(46, yg + 5.2)
ax.text(47.4, yg + 2.0, 'R2', fontsize=7.2, va='center'); ax.text(47.4, yg + 3.5, '91k', fontsize=6.8, va='center', color=D, fontweight='bold')
ax.text(70, yg - 3.0, 'pump runs ~30 s after the O call starts\nand ~95 s after it ends (Carrier: 30 s / 100 s)', fontsize=6.8, color=D, va='center')
# simple coil rungs
for y, t, k, d, r, c in ((41, 'TB2-W2', 'DR', 'D4', 'R4', 'C3'), (48, 'TB2-H1', 'CR2', 'D5', 'R5', 'C4')):
    term(4.5, y, t); wire((8.25, y), (20, y)); drive(y, 20, d, r, '110R', c, '100u', k)
for y, t, k, d, r, c in ((55, 'TB2-G1', 'FR1', 'D6', 'R6', 'C5'), (62, 'TB2-G2', 'FR2', 'D7', 'R7', 'C6')):
    term(4.5, y, t); wire((8.25, y), (20, y)); drive(y, 20, d, r, '110R', c, '100u', k, ret='FRET', xend=89.5)
wire((89.5, 55), (89.5, 62)); dot(89.5, 58.5); wire((89.5, 58.5), (92.05, 58.5)); contact(92.8, 58.5, 'CR1', below=True); wire((93.55, 58.5), (XC, 58.5))
ax.text(89.5, 53.9, 'FRET', fontsize=6.8, color=G, ha='center')
ax.text(95.5, 67.6, 'one CR1 contact in the shared coil return drops both fan relays (rev A: a contact in each feed)', fontsize=6.8, color=D, va='center', ha='right')
# H2
y = 70
term(4.5, y, 'TB2-H2'); wire((8.25, y), (29.25, y)); contact(30, y, 'DR', nc=True); wire((30.75, y), (40, y)); pin(41, y, 'PL2-8')
ax.text(43.5, y, 'to heater relay HR (off board)', fontsize=6.8, color=G, style='italic', va='center')
# Y
y = 78
term(4.5, y, 'TB2-Y'); wire((8.25, y), (22, y)); dot(XR, y); pin(23, y, 'PL2-4'); wire((24.2, y), (47.8, y), c=G, ls=(0, (4, 3)))
ax.text(36, y + 0.9, 'freeze-protection thermostat (off board)', ha='center', va='top', fontsize=6.8, color=G, style='italic')
pin(49, y, 'PL2-5'); wire((50.2, y), (71.25, y)); dot(58, y); contact(72, y, 'CR1'); wire((72.75, y), (83, y)); term(87, y, 'TB2-Y1')
wire((XR, y), (XR, y + 7), (29.25, y + 7)); contact(30, y + 7, 'CR2'); wire((30.75, y + 7), (58, y + 7), (58, y))
ax.text(62, y + 7, 'CR2 (heating) bypasses the freeze stat', fontsize=6.8, color=G, style='italic', va='center')

# ---------------- line voltage
X0 = 112
term(X0 + 4, 8, 'TB1-L1', c=M); wire((X0 + 7.75, 8), (X0 + 15.25, 8), c=M); dot(X0 + 11, 8, c=M)
contact(X0 + 16, 8, 'DR', nc=True, c=M); wire((X0 + 16.75, 8), (X0 + 27.25, 8), c=M); dot(X0 + 22, 8, c=M)
contact(X0 + 28, 8, 'FR1', nc=True, c=M); wire((X0 + 28.75, 8), (X0 + 39.25, 8), c=M); contact(X0 + 40, 8, 'FR2', c=M); wire((X0 + 40.75, 8), (X0 + 50, 8), c=M); pin(X0 + 51, 8, 'PL3-7', c=M)
ax.text(X0 + 53.5, 8, 'fan HIGH', fontsize=8, va='center', color=M, fontweight='bold')
wire((X0 + 22, 8), (X0 + 22, 17), (X0 + 27.25, 17), c=M); contact(X0 + 28, 17, 'FR1', c=M); wire((X0 + 28.75, 17), (X0 + 39.25, 17), c=M); dot(X0 + 34, 17, c=M)
contact(X0 + 40, 17, 'FR2', c=M); wire((X0 + 40.75, 17), (X0 + 50, 17), c=M); pin(X0 + 51, 17, 'PL3-8', c=M); ax.text(X0 + 53.5, 17, 'fan MED', fontsize=8, va='center', color=M, fontweight='bold')
wire((X0 + 34, 17), (X0 + 34, 26), (X0 + 39.25, 26), c=M); contact(X0 + 40, 26, 'FR2', nc=True, c=M); wire((X0 + 40.75, 26), (X0 + 50, 26), c=M); pin(X0 + 51, 26, 'PL3-9', c=M)
ax.text(X0 + 53.5, 26, 'fan LOW', fontsize=8, va='center', color=M, fontweight='bold')
wire((X0 + 11, 8), (X0 + 11, 35), (X0 + 27.25, 35), c=M); contact(X0 + 28, 35, 'PDR', c=M); wire((X0 + 28.75, 35), (X0 + 50, 35), c=M); pin(X0 + 51, 35, 'PL3-4', c=M)
ax.text(X0 + 53.5, 35, 'condensate\npump', fontsize=8, va='center', color=M, fontweight='bold')
# L1 and L2 feed-throughs found by tracing the original board's copper (rev A1 / B1)
dot(X0 + 11, 35, c=M); wire((X0 + 11, 35), (X0 + 11, 49), (X0 + 50, 49), c=M); pin(X0 + 51, 49, 'PL1-1', c=M)
ax.text(X0 + 53.5, 49, 'L1 to control\ntransformer', fontsize=7, va='center', color=M)
dot(X0 + 11, 42, c=M); wire((X0 + 11, 42), (X0 + 50, 42), c=M); pin(X0 + 51, 42, 'PL3-6', c=M)
ax.text(X0 + 53.5, 42, 'L1 out', fontsize=7, va='center', color=M)
term(X0 + 4, 57, 'TB1-L2', c=M); wire((X0 + 7.75, 57), (X0 + 50, 57), c=M); pin(X0 + 51, 57, 'PL3-1, -2', c=M)
ax.text(X0 + 53.5, 57, 'L2 out', fontsize=7, va='center', color=M)
dot(X0 + 22, 57, c=M); wire((X0 + 22, 57), (X0 + 22, 64), (X0 + 50, 64), c=M); pin(X0 + 51, 64, 'PL1-3', c=M)
ax.text(X0 + 53.5, 64, 'L2 to control\ntransformer', fontsize=7, va='center', color=M)

tx = X0; ty = 70
ax.add_patch(Rectangle((tx, ty), 62, 17.5, fc='#f6f6f6', ec='#bbbbbb', lw=0.8))
ax.text(tx + 1.5, ty + 2.2, 'Relay chart (Carrier A07271, reproduced by this netlist)', fontsize=8.5, fontweight='bold')
for i, row in enumerate(['G1 only            FR1               fan LOW', 'G1 + G2          FR1 + FR2     fan MED', 'G2 only            FR2               fan HIGH',
                         'W2 (defrost)     DR opens       fan off, heater relay cut', 'float switch open   CR1 drops   fans and Y1 off (cooling)']):
    ax.text(tx + 1.5, ty + 5.2 + i * 2.6, row, fontsize=8)
ly = 90
ax.add_patch(Rectangle((X0, ly), 62, 10.5, fc='white', ec='#bbbbbb', lw=0.8))
ax.text(X0 + 1.5, ly + 2.0, 'How to read this sheet', fontsize=8.5, fontweight='bold')
ax.text(X0 + 1.5, ly + 4.6, 'Black and red: connectivity from Carrier\'s wiring diagram, the relay labels and copper traced on original boards.', fontsize=7.4)
ax.text(X0 + 1.5, ly + 6.8, 'Blue: component values and rev B changes. These are designed, not copied.', fontsize=7.4, color=D)
ax.text(X0 + 1.5, ly + 9.0, 'Grey: off-board parts, shown only so the pins make sense.', fontsize=7.4, color=G)
ax.text(-1, 104.0, 'Fan-coil relay board, functional replacement for Carrier / Delchi 0170307H23.  All six relays TE Schrack RT424024 (24 VDC coil).  D1-D8 1N4007.  Rev B1, cost-reduced.',
        fontsize=8.5, color=K)
ax.set_xlim(-3, 177); ax.set_ylim(106.5, -8); ax.axis('off')
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
fig.savefig('out/schematic.png'); fig.savefig('out/schematic.pdf')
print('ok')
