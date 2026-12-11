# Findings from photos of original boards

The first release of rev A and rev B had a wiring error that would have stopped either board working in a
fan coil. It was found on 2026-12-11 by tracing the copper on photos of original boards. This document
records what was found, how each conclusion was reached, how confident it is, and what changed in the
designs as a result (now marked rev A1 and rev B1).

Nothing here comes from a board in hand. Every reading is from photos and published documents.

## What was wrong

| Pin | First release | Original board | Effect of the error |
|---|---|---|---|
| PL1 pin 1 | unconnected | L1 | PL1 is the control transformer plug: line voltage out on pins 1 and 3, 24 V back on pins 5 and 6. With pins 1 and 3 open the transformer has no supply, so there is no 24 V and nothing runs. |
| PL1 pin 3 | unconnected | L2 | Same. |
| PL3 pin 6 | unconnected | L1 | An unswitched L1 output. What the unit connects to it is not known. |
| PL2 pin 10 | unconnected | C (24 V common) | A second common on the low-voltage harness. What uses it is not known. |

The first release took its netlist from Carrier's wiring diagram, which draws L2 going to three unmarked
terminals and does not number these pins. The earlier checks could not catch the error because they tested
the design against that same reading of the diagram. `verify.py` now also compares 17 connector pins and the
thermostat terminal order against the copper traced below.

## Evidence

The photos are not stored here. They belong to the sellers, so they are linked.

| Source | What it shows |
|---|---|
| Stock photos supplied by the repository owner: top-down component side, solder side, one oblique view | Sharp enough to follow traces on both sides. Solder side carries a 2022 serial label that hides a few traces. |
| A listing photo of a boxed replacement board supplied by the owner | Box marked 0170307H23, made in France, with a handwritten model 40QKB024 and a unit serial starting 4998. |
| [eBay 137251533879](https://www.ebay.com/itm/137251533879), a used board | 1600 pixel photos of both sides. The solder side has no label, so every trace is visible. |
| [eBay 157577061731](https://www.ebay.com/itm/157577061731) | The sharpest close-up of the resistors. |
| [eBay 273889174095](https://www.ebay.com/itm/273889174095), [128073895052](https://www.ebay.com/itm/128073895052), [156233620963](https://www.ebay.com/itm/156233620963), [296594803726](https://www.ebay.com/itm/296594803726) | Other builds of the same board, used for cross-checks and for the batch differences below. |
| [Parts Town CRR0170307H23](https://www.partstown.com/carrier-hvac/crr0170307h23) | A 20-frame studio spin set at 2000 x 1600. The printed text on capacitors, relays and the transistor is readable. |
| [Carrier 40QAC/40QAQ product data](https://americancoolingandheating.com/wp-content/uploads/carrier-product-data-specifications/40QAC-Q-1PD.pdf) | Wiring diagram A07271 and the fan motor currents. |
| [Carrier 40QA installation, start-up and service instructions](https://www.manualslib.com/manual/2238588/Carrier-40qa.html?page=14) | Sequence of operation only. |

No schematic and no published component values were found, in English, Italian or French searches.

## Method

1. **Same board or not.** Each photo was matched on the part number in the copper and silkscreen, the five
   mounting holes, and the pad pattern of every connector. All of them are the same layout.
2. **Mapping photos to the design.** The design's coordinates were scaled onto each photo (about 4.7 to 7.8
   pixels per millimetre) so that a pad in a photo could be named as a pin. The mapping was checked on
   connector pins with missing positions: PL1 has pins at 1, 3, 5 and 6, PL2 has no pin 7, PL3 has no pin 3
   or 10.
3. **Tracing.** Traces were followed by eye on contrast-enhanced crops, component side and solder side
   separately, then joined at pads and vias. A trace hidden by the serial label on one photo was settled on
   the used board, which has no label.
4. **Reading parts.** Resistor bands were read by four independent readers on different photos: the main
   session (Claude Fable) and three Claude Opus sub-agents, each given a different set of listings and not
   told what the others had read. Printed text on capacitors, relays and the transistor came from the
   Parts Town spin set.
5. **Settling disagreements.** Where readers disagreed on a colour, the reading was tested against three
   things that do not depend on colour: the order of the bands along the body, which band is set apart
   (the tolerance band), and whether the value could work in the circuit.

The repository owner supplied the first photos, directed each step and asked for the cross-check with more
agents.

## Connector pins

| Pin or net | Conclusion | How it was seen | Confidence |
|---|---|---|---|
| TB1 | Two poles about 10 mm apart, two pins per pole. L2 is the pole nearer PL3. | Silkscreen and solder-side pads | High |
| L1 to PL1 pin 1 | Connected | Solder-side trace from the L1 pads, branching to PL1 pin 1 and to a relay contact | High |
| L2 to PL1 pin 3 | Connected | Solder-side trace from the L2 pads round the board edge to PL1 pin 3 | High |
| L2 to PL3 pins 1 and 2 | Connected, and the two pins are bridged | Solder-side trace | High |
| L1 to PL3 pin 6 | Connected | Solder-side trace on the used board. On the stock photo the label hides it. | High |
| PL3 pin 4 | Pump relay normally-open contact | Component-side trace | High |
| PL3 pins 7, 8, 9 | FR2 contacts for high, medium, low | Solder-side traces to the two normally-open contacts, component-side trace to a normally-closed contact | High |
| PL1 pins 5 and 6 | C and R | Component-side traces. Pin 5 joins the common trace that runs round the board edge. | High |
| PL2 pin 10 | C | The edge trace from PL1 pin 5 passes the negative pins of C1 and C2, disappears under the thermostat terminal strip at one end and reappears at the other in the same position, then runs to PL2 pin 10. | Medium to high. The part under the terminal strip cannot be seen. |
| PL2 pin 4 | Y | Solder-side stub to a via on a component-side trace, which joins the Y terminal through a second via | High |
| PL3 pin 5, PL2 pins 6 and 9 | Not connected | No copper on either side | Medium to high |
| TB2 order | G2, G1, Y1, Y, R, O, C, W2, H1, H2 from pin 1 | Silkscreen | High |
| G1, G2, Y1 | Run straight into CR1 | Component-side traces | High |

## Component values on the original

| Part | Value | Evidence | Confidence |
|---|---|---|---|
| CR1 | Finder 55.13.9.024.0000, 24 VDC, 3-pole | Label, several photos | High |
| Small relays | Finder 40.52.9.024.0000 on some boards; 40.31 in the two single-pole positions on others | Labels | High |
| Q1 | 2N1711, an NPN transistor in a metal can | Marking "...1711" in the spin set | Medium to high |
| C1, C2 | 470 uF 63 V, 85 C | Printed sleeve in the spin set | High |
| C3 to C7 | 220 uF 50 V | Printed on C3, C4, C5, C6; C7 partly legible | High for four, medium for C7 |
| D1 to D8 | 1N400x rectifiers | Fragments of print | Medium |
| R4, R5, R6, R7, R8 (one per relay coil) | 82 ohm, 5% | See below | Medium |
| R2, R3 | 100 kilohm, 5% | Brown, black, yellow, gold. Two readers; a third first read the brown as red. | Medium |
| R1 | 270 ohm, 1% | Red, violet, brown plus a tolerance band. A blue metal-film part on some boards, a larger carbon part on others. | Medium |

### How the coil resistor reading was settled

All four readers saw the same order of bands on R4 to R8: an end band, then black, then red, then another end
band. They disagreed on the end bands. One reading is grey, red, black, gold (82 ohm). The other is brown,
black, red, gold (1 kilohm).

Two checks favour 82 ohm:

* **Spacing.** On the sharpest photos the band next to black sits apart from the other three. The band that
  sits apart is the tolerance band, which makes it gold and makes black the multiplier.
* **Arithmetic.** Each resistor is in series with a relay coil fed from half-wave rectified 24 VAC with a
  220 uF capacitor across the coil. Simulated coil voltage at 24 VAC:

| Series resistor | Finder 40 series coil (about 900 ohm) | Finder 55.13 coil (about 600 ohm) |
|---|---|---|
| 12 ohm | 29.2 V | 28.0 V |
| 82 ohm | 21.8 V | 19.2 V |
| 220 ohm | 15.7 V | 12.8 V |
| 1 kilohm | 6.6 V | 4.7 V |

  A 24 V relay will not pull in at 6.6 V, so 1 kilohm cannot be right. 82 ohm puts the coils at 80 to 91
  percent of rated voltage, which is what a designer would aim for.

A meter on a real board would settle it.

### How the original pump delay probably works

This is a hypothesis from the part values. The timer's copper was not traced.

Q1 is a bipolar transistor, so it is driven by current. The likely arrangement is a DC supply held on one
470 uF capacitor, the pump relay coil in series with R1 (270 ohm) and Q1, and the second 470 uF capacitor
charged from the O terminal through one 100 kilohm resistor and feeding Q1's base through the other. 470 uF
with 100 kilohm is a 47 second time constant. A relay releases at a small fraction of its pull-in current, so
the release takes about two time constants, which fits Carrier's stated 100 second off-delay. The 30 second
on-delay fits the faster charge through the two resistors together.

Rev A and rev B use the same idea with a MOSFET (110 kilohm, 91 kilohm, 1000 uF, 2N7000), which was designed
before any of the original's values were known.

## Fan current

Carrier's product data gives the fan motor full-load current at 208/230 V:

| Unit size | 024 | 036 | 048 | 060 |
|---|---|---|---|---|
| Fan current | 0.50 A | 1.30 A | 1.60 A | 2.60 A |

The 048 and 060 have two fan motors. Rev B's relay contacts are rated 8 A, so there is a wide margin. Rev B's
two narrowest line traces are 1.0 mm, which by the IPC-2221 estimate carry 2.4 A for a 10 C rise. At 2.6 A
the estimate is a 12 C rise. That is acceptable, but it is the smallest margin on the board.

## Differences between original boards

Every photo shows the same copper and the same silkscreen, including a "91" after the part number, which may
be the year of the artwork. One board was sold for a unit whose serial suggests 1998, and another carries a
2022 serial label. No sign of a layout revision was found across that span.

The parts fitted do vary:

| What varies | Seen |
|---|---|
| CR1 | Finder 55.13, or Omron MY3-02 24 VDC |
| Small relays | Blue Finder 40.52 and 40.31, or clear-cased relays of the same footprint |
| Capacitors | Blue Lelon and Jianghai parts, or black-sleeved parts |
| R1 | Blue 1% metal film, or a larger carbon film part |
| TB1 | With or without two factory-fitted flying leads |
| Box label | 0170307H23, made in France; 0170307X23, made in Italy |
| Units it is sold for | Carrier 40QKB (box label), 40QAC and 40QAQ (parts listings and wiring diagram); one box was marked by hand for a Bryant 619F cassette |

So the likely history is one artwork used for three decades with second-source parts. The capacitors are all
85 C general-purpose grade.

## What changed in rev A1 and rev B1

* PL1 pin 1 is connected to L1 and PL1 pin 3 to L2.
* PL3 pin 6 is connected to L1.
* PL2 pin 10 is connected to C.
* The L1 link to PL3 pin 6 is on the component side. PL3 pin 6 sits between the pump pin and the fan pins, so
  on one layer it would have to cross the pump trace. The original solves the same crossing by putting the
  pump trace on the component side. Both designs previously kept all line-voltage copper on the solder side;
  this link is the one exception.
* `verify.py` checks the connector pin map against the table above.
* The silkscreen reads REV A1 and REV B1.

Component values were not changed. They were designed against the relay datasheets and still meet them, and
the original's values are medium-confidence readings.

## What followed: rev C

The part values above were also used to work out where the original is most likely to fail: CR1's thin coil
voltage margin, the 85 C capacitors, the slowly switched pump relay, unsealed relays, and no fuse or surge
suppression. [Rev C](rev-c/) is rev B1 with those addressed. That list is an engineering judgement from the
design, not a field record; no failure data for this board was found.

## Still open

* The header maker. The pitch (3.96 mm) and the pin patterns are confirmed, but no maker's mark is legible.
* The original uses a top-entry two-pole line terminal. Both designs use a side-entry screw terminal.
* What the unit connects to PL3 pin 6 and PL2 pin 10.
* The resistor values, and Q1's type, until someone measures a board.
* Whether the common trace really is continuous under the thermostat terminal strip.
* Neither design has been built or tested, and neither has any safety certification.
