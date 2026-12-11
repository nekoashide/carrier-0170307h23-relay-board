import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch

K = '#1a1a1a'; D = '#0b5cad'; M = '#b3261e'; G = '#6b6b6b'
fig, ax = plt.subplots(figsize=(17, 13.6), dpi=150)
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
wire((65.5, y + 2.2), (65.5, y + 6.0)); pin(65.5, y + 7.2, '')
ax.text(67.2, y + 5.6, 'gate, from U1 pin 3 (timer, bottom of sheet)', fontsize=6.8, color=D, va='center')
dot(42, y); wire((42, y), (42, y + 6.0)); pin(42, y + 7.2, '')
ax.text(43.6, y + 5.6, 'rail to R9 (timer supply)', fontsize=6.8, color=D, va='center')
ax.text(20, y + 13.2, 'LD1-LD6 with R13-R18 (10k): one red LED across each relay coil, lit while the relay is energised', fontsize=6.8, color=D, va='center')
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

# ---------------- pump delay timer (rev C)
def vres(x, y0, y1, ref, val):
    ym = (y0 + y1) / 2; wire((x, y0), (x, ym - 1.8)); wire((x, ym + 1.8), (x, y1))
    ax.add_patch(Rectangle((x - 0.9, ym - 1.8), 1.8, 3.6, fc='white', ec=K, lw=1.1, zorder=4))
    ax.text(x + 1.4, ym - 0.7, ref, fontsize=7.2, va='center'); ax.text(x + 1.4, ym + 0.8, val, fontsize=6.8, va='center', color=D, fontweight='bold')
ty0 = 96
ax.text(-1, ty0 - 5.0, 'Pump delay timer', fontsize=10, fontweight='bold'); ax.text(17.5, ty0 - 5.0, '(rev C: CMOS 555 as a threshold switch, so the relay snaps in and out)', fontsize=7.4, color=D, va='center')
pin(13, ty0, 'rail', 'from C1 +'); wire((14.2, ty0), (68, ty0)); res(22, ty0, 'R9', '10k'); dot(30, ty0); dot(40, ty0); dot(50, ty0)
ax.text(31, ty0 - 1.2, 'VCC 12 V', fontsize=6.8, color=G, va='bottom')
wire((30, ty0), (30, ty0 + 1.6)); ax.add_patch(Polygon([(28.9, ty0 + 3.6), (31.1, ty0 + 3.6), (30, ty0 + 1.6)], fc=K, ec=K, zorder=4)); ax.plot([28.9, 31.1], [ty0 + 1.6, ty0 + 1.6], c=K, lw=1.6, zorder=4)
wire((30, ty0 + 3.6), (30, ty0 + 4.6)); gnd(30, ty0 + 4.6); ax.text(27.9, ty0 + 2.6, 'DZ1\n12 V', fontsize=6.8, ha='right', va='center')
cap(40, ty0, 'C8', '100n')
tn = ty0 + 9
vres(50, ty0, tn, 'R1', '110k'); dot(50, tn); wire((44, tn), (68, tn)); cap(58, tn, 'C2', '1000u')
ax.text(51.4, tn - 1.0, 'TMN', fontsize=6.8, color=G, va='bottom')
# U1
ax.add_patch(Rectangle((68, ty0 - 2.5), 13, 14, fc='white', ec=K, lw=1.3, zorder=4))
ax.text(74.5, ty0 + 3.6, 'U1', ha='center', va='center', fontsize=9, fontweight='bold', zorder=5); ax.text(74.5, ty0 + 5.6, 'TLC555', ha='center', va='center', fontsize=7, color=D, fontweight='bold', zorder=5)
for (xx, yy, lab, ha) in ((68.6, ty0, '8 VCC, 4 RESET', 'left'), (68.6, tn, '2 TRIG, 6 THR', 'left'), (80.4, ty0 + 1.5, '3 OUT', 'right'), (80.4, tn, '5 CONT', 'right'), (74.5, ty0 + 10.6, '1 GND', 'center')):
    ax.text(xx, yy, lab, fontsize=6.2, color=G, ha=ha, va='center', zorder=5)
wire((74.5, ty0 + 11.5), (74.5, ty0 + 12.5)); gnd(74.5, ty0 + 12.5)
wire((81, ty0 + 1.5), (89, ty0 + 1.5)); pin(90, ty0 + 1.5, 'GATE'); ax.text(92.0, ty0 + 1.5, 'to Q1 gate', fontsize=6.8, color=G, style='italic', va='center'); dot(85, ty0 + 1.5); vres(85, ty0 + 1.5, ty0 + 8.0, 'R12', '100k'); gnd(85, ty0 + 8.0)
wire((81, tn), (92, tn), (92, tn + 0.0)); cap(92, tn, 'C10', '100n')
# Q2 discharges the timing node during an O call
ty2 = tn + 7
wire((44, tn), (44, ty2), (42.2, ty2)); res(40, ty2, 'R2', '22k'); wire((37.8, ty2), (34, ty2))
ax.add_patch(Rectangle((27, ty2 - 2.2), 7, 4.4, fc='white', ec=K, lw=1.2, zorder=4)); ax.text(30.5, ty2 - 0.6, 'Q2', ha='center', va='center', fontsize=8, fontweight='bold', zorder=5)
ax.text(30.5, ty2 + 1.1, '2N7000', ha='center', va='center', fontsize=6.8, color=D, zorder=5, fontweight='bold')
ax.text(33.4, ty2 - 1.5, 'D', fontsize=6.2, ha='right', zorder=5, color=G); ax.text(27.6, ty2 - 1.5, 'S', fontsize=6.2, zorder=5, color=G); ax.text(30.5, ty2 + 2.0, 'G', fontsize=6.2, ha='center', va='top', zorder=5, color=G)
wire((27, ty2), (24.5, ty2), (24.5, ty2 + 1.0)); gnd(24.5, ty2 + 1.0)
ty3 = ty2 + 8
term(4.5, ty3, 'TB2-O'); wire((8.25, ty3), (30.5, ty3), (30.5, ty2 + 2.2)); diode(13, ty3, 'D2'); cap(18, ty3, 'C9', '1u'); res(24.5, ty3, 'R10', '100k'); dot(30.5, ty3)
wire((30.5, ty3), (36, ty3)); vres(36, ty3, ty3 + 5.6, 'R11', '47k'); gnd(36, ty3 + 5.6)
ax.text(48, ty2 + 5.5, 'Idle: R1 holds TMN at VCC, output low, pump off.\nO call: Q2 pulls TMN down through R2; below 1/3 VCC the pump relay pulls in (about 30 s).\nCall ends: R1 recharges C2; above 2/3 VCC the relay drops out (about 100 s).\nA leaky C2 can only lengthen the run. At power-up the pump runs for about two minutes.',
        fontsize=7.0, color=D, va='top', linespacing=1.5)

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
ax.add_patch(Rectangle((X0 + 33, 56.0), 7, 2.0, fc='white', ec=M, lw=1.2, zorder=4)); wire((X0 + 33.6, 57), (X0 + 39.4, 57), c=M, lw=0.7)
ax.text(X0 + 36.5, 55.4, 'F1  T4A', ha='center', va='bottom', fontsize=7.5, color=D, fontweight='bold')
dot(X0 + 45, 49, c=M); wire((X0 + 45, 49), (X0 + 45, 51.2), c=M); ax.add_patch(Rectangle((X0 + 44.0, 51.2), 2.0, 3.6, fc='white', ec=M, lw=1.2, zorder=4)); wire((X0 + 45, 54.8), (X0 + 45, 57), c=M); dot(X0 + 45, 57, c=M)
ax.text(X0 + 43.4, 53.0, 'RV1\n300 V', fontsize=7, va='center', ha='right', color=D, fontweight='bold')
dot(X0 + 19, 35, c=M); dot(X0 + 37, 35, c=M); wire((X0 + 19, 35), (X0 + 19, 38.6), (X0 + 26.2, 38.6), c=M); wire((X0 + 29.8, 38.6), (X0 + 37, 38.6), (X0 + 37, 35), c=M)
ax.add_patch(Rectangle((X0 + 26.2, 37.6), 3.6, 2.0, fc='white', ec=M, lw=1.2, zorder=4)); ax.text(X0 + 30.6, 39.9, 'RV2 300 V', fontsize=7, va='center', color=D, fontweight='bold')
ax.text(X0 + 53.5, 57, 'L2 out,\nfused', fontsize=7, va='center', color=M)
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
ax.text(X0 + 1.5, ly + 6.8, 'Blue: component values and rev B / rev C changes. These are designed, not copied.', fontsize=7.4, color=D)
ax.text(X0 + 1.5, ly + 9.0, 'Grey: off-board parts, shown only so the pins make sense.', fontsize=7.4, color=G)
ax.text(-1, 129.0, 'Fan-coil relay board, functional replacement for Carrier / Delchi 0170307H23.  All six relays TE Schrack RTE24024, sealed (24 VDC coil).  D1-D8 1N4007.  Rev C, hardened against the failure points of the original.',
        fontsize=8.5, color=K)
ax.set_xlim(-3, 177); ax.set_ylim(131.5, -8); ax.axis('off')
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
fig.savefig('out/schematic.png'); fig.savefig('out/schematic.pdf')
print('ok')
