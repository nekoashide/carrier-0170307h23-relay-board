# Rev A: first-pass replacement for Carrier / Delchi 0170307H23

Superseded on cost by [rev B](../rev-b/). Kept as the baseline.

**Now at rev A1.** The first release left four connector pins unconnected, including the two that feed the
control transformer, so it would not have worked in a unit. That was found by tracing the copper on photos of
original boards and is corrected here. [FINDINGS.md](../FINDINGS.md) has the evidence and the method.

> **Line voltage.** This board switches 208/230 V. The design is an unbuilt, untested thought exercise with no
> safety certification. It is not a Carrier product and is not affiliated with Carrier or Finder.

![Top side, rendered from the Gerbers](docs/render_top_from_gerbers.png)

![Schematic](docs/schematic.png)

![Both copper layers](docs/layout_xray.png)

A thought-exercise design. Nothing here has been built or powered.

## What is recovered and what is designed

| Item | Basis |
|---|---|
| Relay types and count (3x 40.52, 2x 40.31, 1x 55.13, all 24 VDC coils) | Read from the relay labels in the listing photos |
| Which contact does what, connector pin functions | Carrier wiring diagram A07271 (product data 40QAC-Q-1PD, p. 38), where on-board wiring is drawn bold. The pins the diagram does not number (PL1-1, PL1-3, PL3-6, PL2-10) come from copper traced on photos of original boards |
| Relay, connector and mounting-hole positions, board size 94.5 x 146 mm | Scaled from the solder-side photo using relay pin pitch as the ruler, about +/-0.5 mm |
| Part count (8 diodes, 8 resistors, 7 electrolytics, 1 transistor) | Counted in the photos; this design uses the same set and designators |
| Every resistor and capacitor value, diode type, Q1 type | Designed, before any marking could be read. The original's values were later read from sharper photos and are listed in FINDINGS.md. They were not adopted |
| Copper routing | New. The original traces cannot be followed under the relays |

## How the circuit works

Each thermostat call is 24 VAC. A diode half-wave rectifies it, a 56 ohm resistor limits the charging
pulse and a 100 or 220 uF capacitor holds the DC relay coil through the gaps. The capacitor also absorbs
the coil's stored energy at turn-off, so those five channels need no flyback diode. `reports/operating_points.txt`
has the simulated coil voltages from 21.6 to 28 VAC. The original board appears to use the same arrangement
with 82 ohm and 220 uF.

The pump delay relay is fed from R (always on) and switched by Q1. The O call charges C2 through R1 while
R2 bleeds it, so the gate crosses threshold about 30 s after the call starts and falls back about 95 s after
it ends. Carrier's chart says 30 s and 100 s. A 2N7000 threshold can sit anywhere from 0.8 to 3 V, which
moves those times by roughly +/-40 %. Trim R1 if it matters.

## Checks that were run

* Design rules, checked with separate geometry code from the router: 0 errors, every net connected.
  Smallest gaps found: line to 24 V 3.4 mm, line to line 1.66 mm, L2 to other line nets 3.6 mm, 24 V to 24 V 0.7 mm.
* Relay logic, simulated from the routed pad table against Carrier's relay chart and operating sequence:
  12 of 12 cases pass (`reports/logic_check.txt`).
* Connector pin map, compared with the copper traced on original boards: 17 pins, 3 spare positions and the
  thermostat terminal order all match. The first release fails this check on four pins.
* Gerber and drill files read back with an independent parser; the two `render_*_from_gerbers.png`
  images are drawn from those files, not from the design data.

## Changes in rev A1

* PL1 pin 1 is connected to L1 and PL1 pin 3 to L2. PL1 is the control transformer plug.
* PL3 pin 6 is connected to L1, and PL2 pin 10 to C.
* The L1 link to PL3 pin 6 runs on the component side, because on one layer it would have to cross the pump
  trace. All other line-voltage copper is still on the solder side.
* The silkscreen reads REV A1.

## Not resolved

* TB1 and the 3.96 mm headers: the pitch and pin patterns are now confirmed from several photos. The connector
  makers are still a best guess, and the original's line terminal is a top-entry type. Measure a real board or
  the harness before ordering.
* PL3-5, PL2-6 and PL2-9 show no copper on the original and are left unconnected. What the unit connects to
  PL3-6 and PL2-10 is not known.
* Line to 24 V spacing is 3.2 mm by rule. That is not a certified insulation design. The 40.52 relay's own
  pin spacing caps it near 5 mm wherever one relay carries both.
* 24 V traces cross over line-voltage traces on the opposite side of the board in the FR2/PDR coil corridor,
  and below PL1 where the transformer's line and 24 V pins share one connector.
* Routing is automatic apart from three hand-placed links (FANX, FANB and the L1 link to PL3-6). It is
  electrically clean, not tidy.
* Nothing has been built. The checks compare the design with documents and photos, not with a working unit.

## Fabrication notes

2 layers, 1.6 mm FR-4, 2 oz copper recommended (line traces are 1.6 mm, two links 1.0 mm), vias tented.

## Files

| Path | Contents |
|---|---|
| `docs/` | Schematic (PDF and PNG), annotated two-layer layout, renders drawn from the Gerbers |
| `fab/` | Gerbers (copper, mask, silkscreen, outline) and Excellon drill files |
| `bom.csv`, `netlist.csv`, `placement.csv` | Parts, nets with their basis, pad coordinates |
| `reports/` | Design-rule check, relay-logic and pin-map check, simulated coil voltages and timer delays |
| `src/` | Python scripts that generated everything (`design.py` is the source of truth) |

## Sources

* [Carrier 40QAC/40QAQ product data, wiring diagram A07271](https://americancoolingandheating.com/wp-content/uploads/carrier-product-data-specifications/40QAC-Q-1PD.pdf)
* [Finder 40 series datasheet](https://cdn.findernet.com/app/uploads/S40EN.pdf)
* [Finder 55 series datasheet](https://cdn.findernet.com/app/uploads/S55EN.pdf)

## License

MIT, see `LICENSE` in the repository root. It covers the design files, documentation and scripts in this repository.
