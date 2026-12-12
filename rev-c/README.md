# Rev C: rev B hardened against the original's failure points

> **Line voltage.** This board switches 208/230 V. The design is an unbuilt, untested thought exercise with no
> safety certification. It is not a Carrier product and is not affiliated with Carrier, TE or any other vendor named here.

Rev C keeps rev B1's outline, mounting holes, harness connectors and relay logic. It adds protection and
changes the pump timer, aimed at the ways the original board is most likely to fail. A first board costs
about $86, against about $68 for rev B.

![3D render, front](docs/render_3d_front.png)

![3D render, connector side](docs/render_3d_connector_side.png)

The two images above are computer renders, not photographs. The board surface is the Gerber artwork and every
part sits at its designed position, but the part bodies are generic models. The fuse sits behind the two blue
varistors in the second view. `src/render3d/` holds the three.js scene that draws them.

![Top side, rendered from the Gerbers](docs/render_top_from_gerbers.png)

![Schematic](docs/schematic.png)

![Both copper layers](docs/layout_xray.png)

## Why these changes

The weak points of the original were worked out from its part values, which were read from photos
([FINDINGS.md](../FINDINGS.md)). There is no published failure data for this board, so the list is an
engineering judgement, not a field record.

| Weak point of the original | Rev B1 | Rev C |
|---|---|---|
| CR1 coil runs near 80 % of rated voltage | Every coil near 95 % | Unchanged from rev B1 |
| 85 C general-purpose capacitors | 105 C parts | Unchanged from rev B1 |
| Coil resistor for CR1 runs hot | 1 W resistors at about 0.15 W | Unchanged from rev B1 |
| Pump relay is switched slowly by a ramping voltage | Same weakness | Snap action from a CMOS 555 |
| A leaky timing capacitor stops the pump from ever starting | Same weakness | A leaky capacitor can only make the pump run longer |
| Unsealed relays in a damp unit | Flux-proof relays | Sealed relays (TE RTE24024) |
| No fuse | None | 4 A fuse in the fan and pump return |
| No surge or arc suppression | None | Varistors across the line and across the pump contact |
| Nothing shows which relay is being called | Nothing | One LED per relay |

## What changed

**Pump delay timer.** A TLC555 is wired as a threshold switch: its output goes high when the timing node
falls below one third of its supply and low when the node rises above two thirds. The timing node idles
high. An O call turns on Q2, which pulls the node down through R2, and the pump relay pulls in after about
30 s. When the call ends R1 recharges the capacitor and the relay drops out after about 100 s. The 555
output switches in well under a microsecond, so the relay snaps in and out. The delays depend on R1, R2 and
C2 only, not on a transistor threshold or the supply voltage. `reports/timer_check.txt` has the numbers:

| | On-delay | Off-delay |
|---|---|---|
| Carrier's chart | 30 s | 100 s |
| Rev C nominal | 29.5 s | 100.8 s |
| Rev C with the capacitor 20 % low or high | 24 to 35 s | 80 to 123 s |
| Rev A and rev B | about 16 to 50 s | about 60 to 145 s |

Two behaviours are new. At power-up the pump runs for about two minutes, because the timing capacitor starts
empty. And if the timing capacitor leaks, the off-delay grows; past about 36 uA the pump simply stays on. In
the original and in rev A and B a leaky capacitor stops the pump from starting, which ends in a tripped float
switch.

**Sealed relays.** TE RTE24024 in all six positions. It is the wash-tight version of rev B's relay, with the
same footprint and the same coil, so the coil drive is unchanged.

**Fuse.** F1 is a 5 x 20 mm ceramic time-lag fuse, 4 A, 250 V, 1500 A breaking capacity, with axial leads
soldered to the board. It sits in the L2 return of the fan and pump (PL3 pins 1 and 2). Carrier lists the fan
at 0.5 A to 2.6 A depending on unit size.

**Varistors.** RV1 is across L1 and the fused side of L2, so a varistor that fails short blows F1. RV2 is
across the pump relay contact. Both are 300 VAC, 10 mm disc parts.

**Indicators.** LD1 to LD6 are low-current red LEDs, each with a 10 k resistor, wired across one relay coil.
A lit LED means that relay is energised. Each draws about 2 mA.

## Where rev C differs from what was proposed

These were decided during the design and are worth knowing before building one.

* **The timing capacitor is still an electrolytic.** A film capacitor of a few microfarads would need
  10 to 22 megohm resistors for a 100 s delay. On a damp, dusty board a leakage path of that order is
  plausible, and it would upset the timing. Rev C keeps the 1000 uF part with 110 k and 22 k resistors, and
  changes the circuit so that leakage fails toward the pump running.
* **The fuse protects the fan and pump only.** The original passes L1 and L2 straight through to the control
  transformer (PL1) and passes L1 out on PL3 pin 6. What the unit connects there is not known, so those paths
  are left unfused, as on the original. The transformer has its own thermal protection according to Carrier's
  diagram.
* **The two narrow fan links are still 1.0 mm.** They share one gap between the CR2 contacts and the FR2
  coil. On one layer there is no room to widen both, and moving one to the other side would block the 24 V
  traces that have to cross them. By the IPC-2221 estimate the rise at 2.6 A (the largest unit, size 060) is
  about 12 C; at 1.6 A it is about 4 C. For a size 060 unit, order the board in 2 oz copper, which brings the
  estimate to about 4 C and adds about $38 to an order of five.
* **No separate test points.** The thermostat terminal screws already expose R, C and every call signal, and
  every part is through-hole.
* **Cost.** The estimate before the design was $10 to $15 over rev B. It came to $18.

## Cost to build one

| | Rev B1 | Rev C |
|---|---|---|
| Parts | $43.18 | $61.16 |
| Five bare boards (minimum order) | $12.10 | $12.10 |
| Shipping for the boards, 8 to 10 days | $12.71 | $12.71 |
| **First board** | **$67.99** | **$85.97** |

The relays account for $7.80 of the increase and the fuse for $3.41. `bom_priced.csv` has every line with its
source. The relay, timer chip and LED prices were read from distributor pages (two of them stored copies from
October 2026); the varistor and fuse prices are rough conversions from European and Hong Kong listings; three
small parts carry typical prices that were not looked up. The board price is rev B's quote, since the size and
layer count are the same.

## Checks that were run

* Design rules: 0 errors, every net connected. Smallest gaps: line to 24 V 3.4 mm, line to line 1.6 mm,
  L2 to other line nets 3.4 mm, 24 V to 24 V 0.65 mm (`reports/drc_report.txt`).
* Relay logic against Carrier's relay chart and operating sequence: 12 of 12 cases pass.
* Connector pin map against the copper traced on original boards: 17 pins, 3 spare positions and the
  thermostat terminal order all match.
* Rev C wiring: the fuse, both varistors, every timer part and all six indicators are on the nets the
  schematic shows (`reports/logic_check.txt`).
* Timer: time-domain simulation across capacitor tolerance, supply voltage, leakage, power-up and a short
  call (`reports/timer_check.txt`).
* Gerber and drill files read back with an independent parser; the `render_*_from_gerbers.png` images are
  drawn from those files.

## Still open

* Nothing has been built. The timer is a new circuit and needs a bench test with a 24 VAC transformer before
  anything else: check the two delays, the power-up run, and that the relay snaps.
* The O input is high impedance (about 150 kilohm), as it is on the original. A thermostat that leaks current
  through its O output when off could hold the pump on.
* A large surge clamped by RV1 passes through F1 and may blow it. That is the price of fusing the varistor.
* RV1 sits between the fuse, a mounting screw and the PL3 header with 1 to 2.5 mm to each, and the fuse has
  under 1 mm to the line terminal. Check the fit with real parts.
* The header makers are still a best guess, and the original's line terminal is a top-entry type.
* PL3-5, PL2-6 and PL2-9 are unconnected, as on the original. What the unit connects to PL3-6 and PL2-10 is
  not known.
* Some silkscreen labels for the indicator parts overlap relay outlines.
* Two line-voltage links run on the component side: one to RV2 and PL3-6, one to RV1. The rest are on the
  solder side. 24 V traces cross over line-voltage traces on the opposite side of the board.

## Fabrication notes

2 layers, 1.6 mm FR-4, 1 oz copper (2 oz for a size 060 unit), lead-free HASL, vias tented. One unplated
1.4 mm hole at TB1. The automatic router needed the net order in `src/order_ok.json`, found by
`src/try_iter.py`; `src/route_final.py` reproduces the routing.

## Sources

* [Carrier 40QAC/40QAQ product data, wiring diagram A07271 and fan currents](https://americancoolingandheating.com/wp-content/uploads/carrier-product-data-specifications/40QAC-Q-1PD.pdf)
* [DigiKey: Texas Instruments TLC555CP](https://www.digikey.com/en/products/detail/texas-instruments/TLC555CP/277502)
* [DigiKey: Kingbright WP710A10LID](https://www.digikey.com/en/products/detail/kingbright/WP710A10LID/2657763)
* [DigiKey: Littelfuse V300LA10P](https://www.digikey.de/en/products/detail/littelfuse-inc/V300LA10P/1009459)
* [DigiKey: Littelfuse 0215004.MXEP](https://www.digikey.hk/en/products/detail/littelfuse-inc/0215004-MXEP/777436)
* [TE Schrack RT2 datasheet](https://nonprod.docs.rs-online.com/6a0a/0900766b80fce7fb.pdf)
