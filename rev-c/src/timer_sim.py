"""Rev C pump-delay timer: CMOS 555 as a threshold switch. Time-domain simulation of node TMN.
VCC cancels out of the delays because the 555 thresholds are 1/3 and 2/3 of VCC."""
import math, itertools
def run(Roff=110e3, Ron=22e3, C=1000e-6, leak=0.0, vcc=12.0, call=600.0, total=1200.0, v0=None, dt=0.01):
    v = vcc if v0 is None else v0
    out = v < vcc / 3; t_on = t_off = None; t = 0.0
    while t < total:
        o = t < call
        i = (vcc - v) / Roff - (v / Ron if o else 0.0) - leak
        v += i * dt / C; t += dt
        if not out and v < vcc / 3: out = True;  t_on = t if t_on is None else t_on
        if out and v > 2 * vcc / 3:
            out = False
            if t > call and t_off is None: t_off = t - call
    return t_on, t_off, out
L = []
P = L.append
P('Rev C pump delay: TLC555 threshold switch, R1 110k (to VCC), R2 22k (through Q2 during an O call), C2 1000 uF.')
P('Carrier chart: pump on 30 s after the call starts, off 100 s after it ends.')
a = 22 / 132
P(f'Closed form: on = (R1||R2) C ln((1-a)/(1/3-a)) = {110*22/132*1e3*1e-3*math.log((1-a)/(1/3-a)):.1f} s, off = R1 C ln(3(1-a)) = {110*math.log(3*(1-a)):.1f} s, a = R2/(R1+R2)')
on, off, _ = run(); P(f'Nominal simulation: on-delay {on:.1f} s, off-delay {off:.1f} s')
P('')
P('Tolerance corners (C2 +/-20 %, resistors 1 %):')
for c, name in ((0.8, 'C2 -20 %'), (1.0, 'nominal'), (1.2, 'C2 +20 %')):
    on, off, _ = run(C=1000e-6 * c); P(f'   {name:10s} on {on:5.1f} s   off {off:6.1f} s')
on1, off1, _ = run(Roff=110e3*1.01, Ron=22e3*0.99, C=1200e-6); on2, off2, _ = run(Roff=110e3*0.99, Ron=22e3*1.01, C=800e-6)
P(f'   worst spread: on {min(on1,on2):.1f} to {max(on1,on2):.1f} s, off {min(off1,off2):.1f} to {max(off1,off2):.1f} s')
P('')
P('Supply voltage has no effect on the delays (thresholds are ratios of VCC):')
for vcc in (8.0, 10.0, 12.0):
    on, off, _ = run(vcc=vcc); P(f'   VCC {vcc:4.1f} V   on {on:5.1f} s   off {off:6.1f} s')
P('')
P('Capacitor leakage (C2 ages): the off-delay lengthens, and past about 36 uA the pump stays on. It never fails to start.')
for lk in (0, 1e-6, 5e-6, 10e-6, 20e-6, 30e-6, 40e-6):
    on, off, out = run(leak=lk, total=3000.0)
    P(f'   leakage {lk*1e6:4.0f} uA   on {on:5.1f} s   off ' + (f'{off:6.1f} s' if off else 'never (pump stays on)'))
P('')
on, off, out = run(call=0.0, v0=0.0, total=400.0)
t = 0.0; v = 0.0
while v < 8.0: v += (12 - v) / 110e3 * 0.01 / 1000e-6; t += 0.01
P(f'Power-up with C2 empty: the pump runs for {t:.0f} s, then stops.')
on, off, out = run(call=20.0); P(f'A 20 s call (shorter than the on-delay): pump ' + ('runs' if on else 'does not start'))
P('')
P('Timer supply: R9 10k from the pump-relay rail to a 12 V zener.')
for rail, name in ((19.3, 'relay on, 20.4 VAC'), (22.8, 'relay on, 24 VAC'), (33.2, 'relay off, 24 VAC'), (38.8, 'relay off, 28 VAC')):
    i = (rail - 12) / 10e3; P(f'   rail {rail:4.1f} V ({name}): {i*1e3:4.2f} mA available, R9 dissipates {i*i*10e3*1e3:4.0f} mW')
P('   TLC555 draws up to 0.36 mA; the timing network and pull-downs up to 0.11 mA. If the rail is too low for the zener to')
P('   conduct, VCC simply sags and the delays do not change.')
P('')
P('O-call detector: D2 peak-charges C9 (1 uF); R10/R11 divide it for the Q2 gate.')
for vac in (20.4, 24.0, 28.0):
    pk = vac * math.sqrt(2) - 0.7; P(f'   {vac:4.1f} VAC: C9 {pk:4.1f} V, Q2 gate {pk*47/147:4.1f} V (2N7000 needs 3 V at most, 20 V limit)')
P(f'   After the call ends the gate falls below 0.8 V in {147e3*1e-6*math.log(11/0.8):.2f} s.')
open('out/timer_check.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
