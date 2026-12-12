# Rev D: built so that everything else in the unit wears out first

> **Line voltage.** This board switches 208/230 V. The design is an unbuilt, untested thought exercise with no
> safety certification. It is not a Carrier product and is not affiliated with Carrier, TE or any other vendor named here.

Rev D keeps the outline, mounting holes, harness connectors and relay logic of revs A to C, and is laid out
again from scratch around one question: which parts of the board age, and can each be removed, derated or
made to fail safe? It also has to stay easy to fault-find, so it carries eight lamps, a test jumper and a
legend printed on the board.

Cost was not a constraint. Not priced line by line; from typical catalogue prices a first board is roughly
$120 to $140, against about $86 for rev C. Treat that as an estimate.

![3D render, top](docs/render_3d_top.png)

![3D render, front](docs/render_3d_front.png)

![3D render, connector side](docs/render_3d_connector_side.png)

The three images above are computer renders, not photographs. The board surface is the Gerber artwork and
every part sits at its designed position, but the part bodies are generic models. `src/render3d/` holds the
three.js scene that draws them.

![Top side, rendered from the Gerbers](docs/render_top_from_gerbers.png)

![Schematic](docs/schematic.png)

![Both copper layers](docs/layout_xray.png)

## What ages on a relay board, and what rev D does about each

| What wears out | Why | Rev C | Rev D |
|---|---|---|---|
| Electrolytic capacitors | The electrolyte dries out; life halves for every 10 K of temperature. This is the classic end of a board like this. | Seven, long-life 105 C types | **None.** Coil smoothing is by 10 uF film capacitors, timing by counters |
| Pump timer | A timing electrolytic drifts, so the delay drifts with it | CMOS 555 with a 1000 uF timing capacitor | Two CD4541B counter-timers on 10 nF film capacitors and 1 % resistors: 29 s on delay, 98 s off delay |
| Relay contacts on motor loads | Arcing at make and break erodes the contact | 8 A relays everywhere | 16 A relays on the fan feed and the pump, and an RC snubber across the pump |
| Relay contacts on 24 V signals | A few milliamps cannot burn through the film that forms on silver contacts | Silver-nickel | Gold-plated contacts on CR1, CR2 and DR |
| Tracking across the board | Dust and moisture bridge line voltage to 24 V over the years | 3.2 mm line to 24 V | 5.0 mm rule (5.1 mm at the tightest point), air slots at the two tight spots, all relays sealed so the board can be conformal coated |
| Surges | Each one takes a little out of a varistor until it shorts | Two plain varistors behind one fuse | Thermally protected varistor behind fuses in both line legs: at end of life it disconnects itself |
| Shorted thermostat wiring | Burns out the transformer | Nothing | Self-resetting fuse (PTC) in the 24 V feed, and a 51 V clamp behind it |
| Transformer stress | Six half-wave rectifiers draw direct current through the secondary | Half-wave on all six relays | Full-wave bridge on five relays; only the pump relay stays half-wave (see below) |
| Copper heating | Thin copper runs warm at fault currents | 1 oz | 2 oz |
| Logic failure | A dead timer leaves the condensate pump off | Pump off | Gate pull-up: if the logic chip is missing or its output goes open, the pump relay pulls in |

What is left to wear: the relay mechanics and contacts (as I recall the family data sheet, mechanical life is
in the tens of millions of operations, far more than a thermostat will ask for; check it), the lamps (they dim slowly), the
varistor (fails safe), and solder joints and connectors. The harness plugs and the wiring are outside the
board and are just as old as the unit.

## Reading the board

Eight lamps, each labelled on the silkscreen:

| Lamp | Colour | Lit means |
|---|---|---|
| 24V | green | Line is present, both line fuses are good, the transformer works and the 24 V fuse F3 has not tripped |
| DR, FR1, FR2, CR1, CR2 | red | That relay coil has voltage |
| PUMP | red | The pump relay coil has voltage |
| CALL | yellow | The timer sees a cooling call on terminal O |

A relay lamp shows voltage on the coil, not that the contact closed. Lamp on and no output points at the
relay or the load. Lamp off points back toward the thermostat, the wiring or a safety switch.

| What you see | What it means |
|---|---|
| 24V lamp off | Check line at TB1, then F1 and F2 (power off, continuity), then the transformer. If F3 is warm it has tripped: find the 24 V short, it resets when it cools |
| CALL on, PUMP off | The on delay is running. PUMP should light about 30 s after CALL |
| CALL off, PUMP on | The off delay is running. PUMP should go out about 100 s after CALL |
| PUMP on at power-up with no call | Normal. The pump runs for one off delay after every power-up |
| CR1 off with fans dead | CR1 is fed through the condensate switch loop on PL2-3 and PL2-2. With that loop open there are no fans unless heating is called, as in Carrier's chart |

**TEST jumper (JP1).** Fit it and both delays shrink to under half a second, so the whole pump sequence can be
watched on the lamps in a few seconds. Remove it afterwards.

**Meter points.** Everything on the 24 V side, including the timer, is referenced to C, so the black lead
stays on TB2 terminal C (or TP1). TP3 should read about 12 V. TP5 is the timer's pump command: about 12 V
when it wants the pump on. If TP5 is high and the PUMP lamp is off, look at Q1 and R25.

## How it is built

**Line side.** L1 and L2 each pass a T6.3A fuse straight after the terminal block, so the transformer feed,
the fan, the pump and the spare line pin are all fused. The four line relays stand side by side with their
contacts toward the line connectors and their coil pins toward the 24 V area. Every line-voltage trace was
placed by hand. Two short runs are on the component side: the HIGH lead, which has to cross the others, and
a link between the pump relay's two NO pins.

**Coil supplies.** DR, FR1, FR2, CR1 and CR2 each have a 68 ohm series resistor, four 1N4007 as a bridge and a
10 uF film capacitor. From the simulation, at 24.0 VAC and 50 Hz the coil sees 24.6 V mean with ripple from
18.7 V to 30.2 V. The series resistors dissipate about 0.07 W in 1 W parts.

**Pump relay and timer.** The timer has to tell "O connected to R" from "O floating", and it can only do that
if its ground is the 24 V common. A full-wave bridge has no such ground, so the pump relay keeps a half-wave
supply: one diode, 47 ohm and three 10 uF film capacitors. A 2N7000 switches the relay. Two CD4541B
counter-timers do the delays and a CD4093B latch remembers the state:

* the on-delay timer counts while O is on and sets the latch after 29.4 s
* the off-delay timer counts while O is off and clears the latch after 98.0 s
* a call shorter than the on delay never starts the pump
* a call that returns during the off delay keeps the pump running

**24 V input.** The 24 V from the transformer plug comes down a corridor on the component side between the two
pairs of line relays, passes the PTC fuse F3 and is then clamped by TVS1.

## Proposed in the design discussion and not done

| Proposed | Done instead | Why |
|---|---|---|
| AC-coil relays with no rectifier at all | DC coils on bridge rectifiers with film capacitors | AC coils chatter and overheat in a brownout. The capacitor was the part that aged, so I removed the capacitor type, not the rectifier |
| 6.4 mm between line and 24 V | 5.0 mm rule, 5.1 mm minimum, two air slots | The original connector PL1 puts line and 24 V pins 5.6 mm apart, and DR has to switch both in one relay with 5.1 mm between its poles. Slots are milled at both places |
| Snubbers across the fan contacts | Snubber on the pump only | No room on the fan leads. The fan feed gets the 16 A relay instead |
| Derate everything by half | Film capacitors run at up to 75 % of rated voltage | The 10 uF 50 V part is the largest that fits. Unloaded at 28 VAC it sees 37 V. Everything else is at half rating or below |
| A lamp on the line side | The 24V lamp | No clean place for it. The 24V lamp already proves line, both fuses and the transformer |

## Checks that were run

All from the files in `src/`, with the outputs in `reports/`.

| Check | Result |
|---|---|
| Design rules (`drc.py`) | 0 errors. Line to 24 V 5.10 mm, line to line across a relay contact 1.62 mm, L1 side to L2 side 3.50 mm, 24 V to 24 V 0.50 mm, line copper to a mounting hole centre 5.96 mm, copper to slot 1.80 mm |
| Behaviour against Carrier's relay chart (`verify.py`) | 15 of 15 cases, including each fuse open |
| All 64 relay combinations | Never more than one fan lead live |
| Connector pins against the traced original | 17 pins, 3 spare pins and the thermostat strip order match |
| Wiring against a second, hand-written table | 161 entries match, every part covered, every diode direction checked |
| Coil supplies (`sim.py`) | The model gives pull-in down to 16.8 VAC with a cold coil and 20.0 VAC with the coil at 85 C, using the data sheet's 70 % pull-in figure |
| Timer logic model (`sim.py`) | 6 of 6 sequences, including power-up, short call, returning call and the test jumper |
| Gerber read-back | 6 layers parsed, 339 plated and 6 unplated holes |

Board: 298 pads, 74 nets, 102 parts, 41 vias, two layers.

## What is not proven

* **Nothing has been built or tested.** The checks above prove the files agree with each other and with the
  relay chart. They do not prove a board works.
* **Lifetime is a design intent, not a measurement.** "Outlasts the unit" follows from removing the known
  wear-out parts. Nobody has run this board for twenty years.
* **Hot-coil margin is thin.** A relay coil at 85 C needs 20.0 VAC to pull in and the usual low limit is
  20.4 VAC. That is 0.4 V of margin. It only matters for a relay that has to pull in while already hot.
* **Fuse and PTC values are assumptions.** T6.3A was chosen because the 3.96 mm header pins are 7 A parts.
  1.6 A for F3 assumes a transformer of about 40 VA. Check the unit before choosing.
* **The 16 A relay's pin pattern** is taken from the 2-pole drawing with both rows tied. Check the RTD14024
  drawing before ordering. RTE24024 fits the same pads.
* **The off-delay oscillator runs at 334 Hz.** The CD4541B formula is stated for 1 kHz to 100 kHz, so the
  98 s figure needs a bench check. The spread of 83 to 113 s in the report is my estimate.
* **Part body sizes** of the film capacitors, the X2 capacitor and the PTC come from memory of the data sheets.
* **Creepage was not assessed against a safety standard.** 5 mm and the slots are engineering choices.
* The header maker is still a best guess, as in the earlier revisions.
* Many small parts stand on end to fit. That is weaker under vibration than parts lying flat.

## Ordering notes

* Two layers, 1.6 mm FR-4, **2 oz copper**, ENIG finish. Ask for laminate with CTI 600 if the fab offers it.
* The two slots are drawn as closed outlines in the Edge_Cuts file. Tell the fab they are routed slots.
* After the board passes its tests, conformal coat both sides. Mask the terminal blocks, the three headers,
  the test jumper pins and the fuse bodies.
* The fuses are soldered-in pigtail types. A blown fuse is a soldering job, by design: no clip to corrode.

## Before trusting a built board

1. Check every diode and lamp direction against the silkscreen bar before power.
2. Power the 24 V side alone from a bench transformer. 24V lamp on, TP3 at 12 V.
3. With the TEST jumper fitted, bridge R to O and watch CALL, then PUMP, then remove the bridge.
4. Remove the jumper and time both delays with a watch.
5. Bridge R to each thermostat terminal in turn and compare the lamps with the relay chart.
6. Repeat step 5 at 20.4 VAC and 28 VAC from a variable transformer.
7. Only then connect line voltage, through an isolating transformer and a low-value fuse.

## Files

| Path | What it is |
|---|---|
| `fab/` | Gerbers and drill files |
| `bom.csv`, `netlist.csv`, `placement.csv` | Parts list with notes, net list with the basis of each net, pad positions |
| `docs/` | Schematic, layout drawing, Gerber renders, 3D renders |
| `reports/` | Outputs of the checks |
| `src/design.py` | Pads, nets, rules and the hand-placed line-voltage copper: the source of truth |
| `src/ripup.py` with `route.py` | Routes the 24 V nets (`python3 ripup.py 10 mid`, then copy `routes_fin_mid.json` to `routes.json`) |
| `src/drc.py`, `verify.py`, `sim.py` | The checks |
| `src/export.py`, `schem.py`, `xray.py` | Fabrication files and drawings |
