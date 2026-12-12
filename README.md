# Fan-coil relay board: an AI design-refinement experiment

> **Line voltage.** These boards switch 208/230 V. All four revisions are unbuilt, untested thought exercises with no
> safety certification. This is not a Carrier product and is not affiliated with Carrier or any vendor named here.

This repository explores the capabilities of Fable, Anthropic's Claude Fable model, to reverse-engineer a
hardware design, refine it to save cost, harden it, and then redesign it for the longest possible life. All four revisions were produced in one conversation, in a
session configured for `claude-fable-5-2`. The model worked from a distributor listing with three photos,
Carrier's published wiring diagram, relay datasheets and live distributor prices. A person set the goals and
approved each step. Nobody has built or tested any of the boards.

**The first release was wrong, and the same process found it.** Later in the same conversation the model
traced the copper on sharper photos of original boards and found four connector pins it had left unconnected.
Two of them feed the control transformer, so neither board would have worked in a unit. Both designs are now
corrected (rev A1 and rev B1). [FINDINGS.md](FINDINGS.md) records the evidence, the method, the original's
component values and how each conclusion was reached, including a cross-check by three Claude Opus sub-agents.

The subject is the Carrier / Delchi 0170307H23, a relay logic board for 40QA ceiling-suspended fan coils that
listed at $1,234.66. It has no microcontroller: six relays, eight diodes, eight resistors, seven capacitors and
one transistor.

![Rev B, rendered from the Gerbers](rev-b/docs/render_top_from_gerbers.png)

## The four revisions

| | [Rev A](rev-a/) | [Rev B](rev-b/) | [Rev C](rev-c/) | [Rev D](rev-d/) |
|---|---|---|---|---|
| Goal | Reproduce the board from photos and Carrier's diagram | Same behaviour and fit, lower cost | Rev B hardened against the original's likely failure points | Remove every part that wears out, and stay easy to fault-find |
| Relays | Finder 40.52 x3, 40.31 x2, 55.13 x1 | TE Schrack RT424024 x6 | TE Schrack RTE24024 x6, sealed | TE Schrack RTD14024 x2, RTE24024 x1, RTE25024 x3, all sealed |
| Pump timer | Slow ramp into a MOSFET | Same | CMOS 555 threshold switch, snap action | Two counter-timers and a latch, no timing capacitor that ages |
| Protection | None | None | Fuse, two varistors, an LED per relay | Fuse in each line leg, self-disconnecting varistor, resettable fuse and clamp on 24 V, pump snubber, eight lamps, test jumper |
| Copper | 2 oz recommended | 1 oz with wider line traces | 1 oz | 2 oz |
| Parts | $80.83 | $43.18 | $61.16 | not priced |
| Five bare boards | $49.80 | $12.10 | $12.10 | not priced |
| First board, with 8 to 10 day board shipping | $143.34 | $67.99 | $85.97 | roughly $120 to $140 (estimate) |
| Design-rule check | 0 errors | 0 errors | 0 errors | 0 errors |
| Relay-logic check against Carrier's chart | 12 of 12 | 12 of 12 | 12 of 12 | 15 of 15 (adds three fuse cases) |
| Connector pin map against the original's traced copper | 17 of 17 | 17 of 17 | 17 of 17 | 17 of 17 |

Rev B's saving comes from four changes: dropping the 2 oz copper, using one cheaper relay type in all six
positions, rewiring one relay so it needs two poles and not three, and replacing an oversized line terminal.
[rev-b/README.md](rev-b/README.md) explains each one.

Rev C spends $18 of that saving on reliability. The original's weak points were worked out from its part
values, and rev C addresses the ones rev B left: the slowly switched pump relay, unsealed relays, and the
lack of a fuse or surge suppression. [rev-c/README.md](rev-c/README.md) lists what it does and where it
departs from what was first proposed.

Rev D ignores cost and asks a different question: which parts of the board age, and can each one be removed,
derated or made to fail safe? It has no electrolytic capacitors, times the pump with counters, fuses both
line legs, widens the spacing between line voltage and 24 V, and is laid out again from scratch. It also
carries eight lamps, a test jumper and a printed legend so a technician can fault-find it.
[rev-d/README.md](rev-d/README.md) lists what it does, what was proposed and not done, and what is not proven.

![Rev D, 3D render](rev-d/docs/render_3d_top.png)

## What the experiment did and did not show

The model recovered the netlist from Carrier's own diagram, measured the layout from a photo, designed the
missing component values, routed the board, wrote its own design-rule and relay-logic checks, priced the parts
and then found the cost reductions. Each revision's README separates what was recovered from what was designed
and lists what is still a guess.

It did not show that any of the boards works. The first release passed every check the model had written and was
still wrong, because those checks tested the design against the model's own reading of Carrier's diagram. The
error surfaced only when independent evidence was added: photos sharp enough to follow the original's traces.
The connector makers are still a guess, the insulation spacings are not a certified design, the original's
resistor values are medium-confidence readings from photos, and no hardware exists.

## Layout of this repository

Each revision folder holds `docs/` (schematic, layout, renders), `fab/` (Gerbers and drill files), `reports/`
(check outputs), `src/` (the Python that generated everything) and the BOM, netlist and placement tables.
`FINDINGS.md` covers the photo evidence and the corrections.

## License

MIT, see `LICENSE`.
