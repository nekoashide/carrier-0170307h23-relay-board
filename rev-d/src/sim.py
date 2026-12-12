"""Rev D numbers: coil supplies (time-stepped), timer supply, and the pump-delay logic (behavioural, from the CD4541B data sheet)."""
import numpy as np
RCOIL = 1440.0          # RT 24 VDC coil at 23 C
def hot(r, t): return r * (234.5 + t) / (234.5 + 23)

def bridge(vac, f=50, Rs=68.0, C=10e-6, Rc=RCOIL, led=10e3):
    """full wave: series resistor on the AC side, four diodes, film capacitor across coil + lamp"""
    dt = 4e-6; T = 1 / f; n = int(10 * T / dt); vc = 0.0; vs = []; ir = []
    for i in range(n):
        v = abs(vac * 1.4142 * np.sin(2 * np.pi * f * i * dt)) - 1.5
        ich = (v - vc) / Rs if v > vc else 0.0
        il = vc / Rc + max(vc - 1.8, 0) / led
        vc += (ich - il) * dt / C
        if i > n - int(T / dt): vs.append(vc); ir.append(ich)
    vs = np.array(vs); ir = np.array(ir)
    return vs.mean(), vs.min(), vs.max(), (ir ** 2).mean() * Rs

def half(vac, f=50, Rs=47.0, C=30e-6, Rc=RCOIL, led=10e3, logic=2.2e3, relay_on=True):
    """pump relay: one diode, series resistor, three film capacitors; also feeds the 12 V timer supply through R9"""
    dt = 4e-6; T = 1 / f; n = int(14 * T / dt); vc = 0.0; vs = []; ir = []
    for i in range(n):
        v = vac * 1.4142 * np.sin(2 * np.pi * f * i * dt) - 0.75
        ich = (v - vc) / Rs if v > vc else 0.0
        il = (vc / Rc + max(vc - 1.8, 0) / led if relay_on else 0.0) + max(vc - 12.0, 0) / logic
        vc += (ich - il) * dt / C
        if i > n - int(T / dt): vs.append(vc); ir.append(ich)
    vs = np.array(vs); ir = np.array(ir)
    return vs.mean(), vs.min(), vs.max(), (ir ** 2).mean() * Rs

print('Five full-wave coil supplies (DR, FR1, FR2, CR1, CR2): 68 R + bridge + 10 uF film, coil 1440 R, lamp 10 k')
print('  24 VAC input   coil V mean / min / max     series-resistor W')
for f in (50, 60):
    for vac in (20.4, 24.0, 26.4, 28.0):
        m, lo, hi, p = bridge(vac, f)
        print(f'  {vac:4.1f} V {f} Hz    {m:5.1f} / {lo:5.1f} / {hi:5.1f} V        {p:.3f}')
m, lo, hi, p = bridge(20.4, 50, Rc=hot(RCOIL, 85))
print(f'  hot coil (85 C, {hot(RCOIL,85):.0f} R) at 20.4 VAC 50 Hz: mean {m:.1f} V; a hot coil needs {0.7*24*hot(1,85):.1f} V to pull in (70 % of 24 V at 23 C, scaled)')
lowest = None
for vac in np.arange(14.0, 24.1, 0.2):
    if bridge(vac, 50)[0] >= 16.8: lowest = vac; break
print(f'  lowest input that still gives 16.8 V (pull-in limit, cold coil): {lowest:.1f} VAC')
for vac in np.arange(16.0, 26.1, 0.2):
    if bridge(vac, 50, Rc=hot(RCOIL, 85))[0] >= 0.7 * 24 * hot(1, 85): print(f'  same for a coil at 85 C: {vac:.1f} VAC'); break
m, lo, hi, p = bridge(28.0, 50, Rc=1e12, led=10e3)
print(f'  capacitor voltage with the coil unplugged at 28 VAC: {hi:.1f} V peak (film capacitor rated 50 V)')
print()
print('Pump relay supply (half wave): 1N4007 + 47 R + 3 x 10 uF film, coil 1440 R + lamp + timer supply')
for f in (50, 60):
    for vac in (20.4, 24.0, 26.4, 28.0):
        m, lo, hi, p = half(vac, f)
        m0, lo0, hi0, p0 = half(vac, f, relay_on=False)
        print(f'  {vac:4.1f} V {f} Hz  relay on: {m:5.1f} / {lo:5.1f} / {hi:5.1f} V, R3 {p:.3f} W   relay off: {lo0:5.1f} to {hi0:5.1f} V')
print()
print('Timer supply: R9 2k2 from the pump-relay rail, 12 V zener')
for label, v in (('lowest rail (20.4 VAC, relay on, trough)', half(20.4, 50)[1]), ('highest rail (28 VAC, relay off)', half(28.0, 50, relay_on=False)[2])):
    i = (v - 12) / 2.2e3
    print(f'  {label}: {v:.1f} V -> {i*1e3:.2f} mA available, R9 {i*i*2.2e3*1e3:.0f} mW, zener at most {i*12*1e3:.0f} mW')
print('  load on 12 V: two CD4541 oscillators + CD4093 (well under 0.3 mA), call lamp 0.7 mA, pull-ups 0.24 mA when O is on')
print()
print('Indicator and resistor loads')
print(f'  coil lamp: (24 - 1.8) / 10k = {(24-1.8)/10:.1f} mA ; 24 V lamp: half wave through 4k7, about {(0.45*24-2.0)/4.7:.1f} mA mean')
print(f'  line snubber: 47 nF at 230 V 50 Hz passes {230*2*np.pi*50*47e-9*1e3:.1f} mA, {(230*2*np.pi*50*47e-9)**2*100*1e3:.2f} mW in R21')
print()

# ---------------------------------------------------------------- pump delay logic
def t4541(Rtc, Ctc, N): return 2 ** (N - 1) * 2.3 * Rtc * Ctc
T_ON, T_OFF = t4541(39e3, 10e-9, 16), t4541(130e3, 10e-9, 16)
print(f'CD4541B timing (f = 1 / (2.3 Rtc Ctc), output changes after 2^(N-1) cycles, N = 16 with A = B = 1):')
print(f'  on delay  Rtc 39k,  10 nF: oscillator {1/(2.3*39e3*10e-9):.0f} Hz, {T_ON:.1f} s')
print(f'  off delay Rtc 130k, 10 nF: oscillator {1/(2.3*130e3*10e-9):.0f} Hz, {T_OFF:.1f} s')
print(f'  TEST jumper fitted (B = 0, N = 8): {t4541(39e3,10e-9,8)*1e3:.0f} ms and {t4541(130e3,10e-9,8)*1e3:.0f} ms')
print(f'  with 1 % resistors, 5 % capacitors and the data-sheet oscillator spread, expect roughly +/-15 %: {T_ON*0.85:.0f}-{T_ON*1.15:.0f} s and {T_OFF*0.85:.0f}-{T_OFF*1.15:.0f} s')

def run(calls, t_end, test=False, dt=0.005):
    """calls = list of (t_on, t_off) for the O terminal. Returns list of (time, pump) changes."""
    ton = t4541(39e3, 10e-9, 8 if test else 16); toff = t4541(130e3, 10e-9, 8 if test else 16)
    c1 = c2 = 0.0; q1 = q2 = 1; nsp = 0.0; nsp_l = 0; pq = None; npq = 1; log = []
    opk = 0.0
    for k in range(int(t_end / dt)):
        t = k * dt
        o = any(a <= t < b for a, b in calls)
        opk += ((1.0 if o else 0.0) - opk) * (dt / 0.01 if o else dt / 0.147)      # C9: fast charge, 147 ms discharge
        no = 0 if opk > 0.25 else 1; oc = 1 - no
        if no: c1 = 0.0; q1 = 1                      # U1 master reset while there is no call
        elif q1: c1 += dt; q1 = 0 if c1 >= ton else 1
        if oc: c2 = 0.0; q2 = 1                      # U2 master reset while there is a call
        elif q2: c2 += dt; q2 = 0 if c2 >= toff else 1
        nsp += (q1 - nsp) * dt / 0.1                 # R24 100k, C15 1 uF
        if nsp > 0.6: nsp_l = 1                      # Schmitt input
        elif nsp < 0.4: nsp_l = 0
        for _ in range(3):
            new_pq = 0 if (nsp_l and npq) else 1; npq = 0 if (q2 and new_pq) else 1
        if new_pq != pq: log.append((round(t, 2), new_pq)); pq = new_pq
    return log

def show(name, calls, t_end, expect, test=False):
    log = run(calls, t_end, test)
    ok = len(log) == len(expect) and all(l[1] == e[1] and abs(l[0] - e[0]) <= e[2] for l, e in zip(log, expect))
    print(f"  {'ok ' if ok else 'BAD'} {name:46s} pump: " + ', '.join(f"{'ON' if s else 'off'} at {t:.1f} s" for t, s in log))
    return ok
print('Pump relay behaviour (logic model):')
res = [
 show('power-up, no call', [], 150, [(0, 1, .05), (T_OFF, 0, .3)]),
 show('power-up with O already on', [(0, 400)], 60, [(0, 1, .05)]),
 show('call from 200 s to 400 s', [(200, 400)], 600, [(0, 1, .05), (T_OFF, 0, .3), (200 + T_ON, 1, .5), (400 + T_OFF, 0, .6)]),
 show('20 s call (shorter than the on delay)', [(200, 220)], 400, [(0, 1, .05), (T_OFF, 0, .3)]),
 show('call resumes 50 s after it ended', [(200, 300), (350, 450)], 700, [(0, 1, .05), (T_OFF, 0, .3), (200 + T_ON, 1, .5), (450 + T_OFF, 0, .6)]),
 show('TEST jumper: call from 5 s to 10 s', [(5, 10)], 15, [(0, 1, .05), (0.38, 0, .1), (5.11, 1, .3), (10.38, 0, .3)], test=True),
]
print('  logic model:', 'PASS' if all(res) else 'FAIL')
