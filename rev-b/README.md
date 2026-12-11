# Rev B: cost-reduced replacement for Carrier / Delchi 0170307H23

> **Line voltage.** This board switches 208/230 V. The design is an unbuilt, untested thought exercise with no
> safety certification. It is not a Carrier product and is not affiliated with Carrier, TE or any other vendor named here.

Rev B keeps rev A's outline, mounting holes, harness connectors and behaviour at the terminals, and cuts the cost
of a first board from about $143 to about $68.

![3D render, front](docs/render_3d_front.png)

![3D render, connector side](docs/render_3d_connector_side.png)

The two images above are computer renders, not photographs. The board surface is the Gerber artwork and every
part sits at its designed position, but the part bodies are generic models.

![Top side, rendered from the Gerbers](docs/render_top_from_gerbers.png)

![Schematic](docs/schematic.png)

![Both copper layers](docs/layout_xray.png)

## What changed and why

| Change | Rev A | Rev B | Saves |
|---|---|---|---|
| 1 oz copper instead of 2 oz, wider line traces | $49.80 | $12.10 | $37.70 |
| One relay type, six TE Schrack RT424024 | $53.25 | $27.42 | $25.83 |
| Line terminal: Phoenix 1935174 with the centre pole unused | $11.16 | $0.72 | $10.44 |
| One 105 C capacitor type for all six coil channels | $4.86 | $3.91 | $0.95 |
| Diodes bought as a 10-pack | $2.01 | $1.58 | $0.43 |

**CR1 went from three poles to two.** Rev A copied the original: one CR1 contact in each fan-relay feed and one in
the Y1 line, which needs a 3-pole relay. Rev B puts a single CR1 contact in the shared return of the FR1 and FR2
coils (net `FRET`). Opening it drops both fan relays, and the two input diodes block any path from one channel
into the other. The relay-logic check gives the same result in all 12 cases as rev A.

**One relay type.** The RT424024 is a 2-pole 8 A relay and costs less than TE's own 1-pole version, so it is used
in all six positions. FR1 and PDR leave one pole unused. Its footprint is taken from TE drawing S0418-CA.

**Coil drive retuned.** The TE coil is 1440 ohm, against 900 ohm for the Finder relays, so the series resistor is
now 110 ohm. TE gives the operative range as IEC 61810 class 2, which is 20.4 to 26.4 V on a 24 V coil. The
simulated coil voltage stays inside that from 21.6 to 27 VAC at the thermostat terminals and is 0.3 V over at
28 VAC (`reports/operating_points.txt`). The Finder coils in rev A tolerated a wider range.

**1 oz copper.** L1 and L2 are 2.0 mm, the switched fan and pump lines 1.6 mm, and the two links that share the
gap between CR2 and the FR2 coil are 1.0 mm. By the IPC-2221 estimate those carry 4.0 A, 3.4 A and 2.4 A for a
10 C rise. The fan motor current was not confirmed, so check the nameplate.

**Capacitors.** Rev A's 100 uF part was rated 85 C. Moving to a 5 mm lead pitch allows the 105 C Panasonic FC part,
which is also cheaper in a 10-pack.

## Cost to build one

| | Rev A | Rev B |
|---|---|---|
| Parts | $80.83 | $43.18 |
| Five bare boards (minimum order) | $49.80 | $12.10 |
| Shipping for the boards, 8 to 10 days | $12.71 | $12.71 |
| **First board** | **$143.34** | **$67.99** |

Prices were read from Newark, DigiKey and a live JLCPCB quote on 2026-12-11; several Newark pages were stored
copies from the previous three months. Distributor shipping and sales tax are not included. `bom_priced.csv` has
every line with its source. The original board listed at $1,234.66 at the time.

## Checks that were run

* Design rules: 0 errors, every net connected. Smallest gaps: line to 24 V 3.4 mm, line to line 1.6 mm,
  L2 to other line nets 5.6 mm, 24 V to 24 V 0.7 mm (`reports/drc_report.txt`).
* Relay logic, simulated from the routed pad table against Carrier's relay chart and operating sequence:
  12 of 12 cases pass (`reports/logic_check.txt`). Each coil now needs its return path as well as its feed.
* Gerber and drill files read back with an independent parser; the `render_*_from_gerbers.png` images are
  drawn from those files.

## Still open

* Everything listed as unresolved in rev A still applies: the unnamed connector pads, the L2 pin assumption,
  and the header family and pitch, which were inferred from a photo.
* The centre pin of the line terminal drops through an unplated hole. Each side has 3.0 mm from the pad to that
  hole.
* The 10-pole terminal had no US listing; its price is a rough conversion of the UK one.
* A 2N7000 threshold spread still moves the pump delays by roughly 40 percent either way.
* Routing is automatic apart from three hand-placed line-voltage links (FANA, FANX, FANB).

## Fabrication notes

2 layers, 1.6 mm FR-4, 1 oz copper, lead-free HASL, vias tented. One extra unplated 1.4 mm hole at TB1.

## Sources

* [Carrier 40QAC/40QAQ product data, wiring diagram A07271](https://americancoolingandheating.com/wp-content/uploads/carrier-product-data-specifications/40QAC-Q-1PD.pdf)
* [TE Schrack RT2 datasheet](https://nonprod.docs.rs-online.com/6a0a/0900766b80fce7fb.pdf)
* [Newark: TE Schrack RT424024](https://www.newark.com/te-connectivity-schrack/rt424024/power-relay-dpdt-24vdc-8a-pc-board/dp/16F393)
* [DigiKey: Phoenix Contact 1935174](https://www.digikey.com/en/products/detail/phoenix-contact/1935174/568615)
* [Newark: Panasonic EEU-FC1J101](https://www.newark.com/panasonic/eeu-fc1j101/aluminum-electrolytic-capacitor/dp/25M9184)
* [JLCPCB instant quote](https://cart.jlcpcb.com/quote)
