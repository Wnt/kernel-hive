# General Magic DataRover 840: sources

MEASURED: a published figure. SCALED: from photos. ESTIMATE: no source gives it.
The photos were compared locally only; none is in the repository, and no texture is made from one. P01 to P12 (without 03 and 05) are the photos of pdamuseum.eu,
V plus date and time are those of the teardown on oldvcr.blogspot.com.

**How the photos were measured.** The lit picture of 480 x 320 dots and the marks on the face gave the camera of each of eight photos; every
other feature was read where its sight line meets its wall. Most points agree within 3 pixels. P10 (right end) was 5.7 mm off near the front
corner and was corrected with P07 and P12. P11 (underside) is good to about 2 mm. The finished model was laid beside P12 from the same camera.
The board was squared up on its outline and its connectors, and every part read from V1116 130216, 131102 and 131940.

## Outside

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Size, weight | 185 x 113 x 34 mm, 500 g | pdamuseum.eu; pencomputing.com, DataRover 840 | MEASURED |
| Thickness beside the battery end | 31 mm, parting line 14.8 mm down | P07, P10 | SCALED |
| Outline: bowed front, step at the battery end | as traced | P01, P11, P12 | SCALED |
| Picture | 480 x 320 dots, 105.3 x 70.2 mm | dots published; size from P01 | MEASURED / SCALED |
| OPTION buttons, MIC and speaker holes, finger hollow, reset | in place | P01, P12, V1202 230226 | SCALED |
| Rabbit in the hat, lettering | traced as strokes, dim teal as in P04; Nimbus Sans stands for the real type | P01, V1202 230226 | SCALED |
| Rear wall: DC 12V, PHONES, TEL LINE, BACK LIGHT | in place | P09, V1121 110643 | SCALED |
| Right end: PC CARD, Magic Bus door, eject buttons | in place | P10, V1121 110652 | SCALED |
| Left end: contrast wheel, power slide | in place | P08 | SCALED |
| Underside: label, doors, lock, five screws | label without its serial number | P11 | SCALED, about 2 mm |
| Cover, hinge block, strut; lean of 57 degrees | cover folded round, its tab in the strut | P07, P12 | SCALED |
| Stylus | 115 mm | P01, V1202 230226 | SCALED |

## Lamps and parts that open

Code: `datarover_live.py`. The machine has no lamp: none is seen on any of its sides (P01 to P12).

| Name | What it is | Source | Basis |
|---|---|---|---|
| `door_bus` | the Magic Bus door falls outwards on its lower edge; it is a shell that goes round the front corner | P10 and V1121 110652 show it open | SCALED; 100 degrees and the 1.4 mm wall ESTIMATE |
| Magic Bus port | steel shell with its two upper corners cut, 10.8 x 7 mm, a black tongue with seven gold contacts on each side | the same | SCALED; depth ESTIMATE |
| `door_tel` | the door with the handset turns on the comb at its left edge (at the right when seen from behind) | V1121 110643 shows it open | SCALED; 105 degrees ESTIMATE |
| Telephone socket | black, four contacts on the side of the back light switch | the same | contacts SCALED, inner shape and depth ESTIMATE |
| PC Card slots | nothing opens: a dummy card fills each slot (V1108 115043), and its button pushes it out only to make room for a card | V1108 115043 | seen |

The teeth of the telephone door now have 0.12 mm of room between those of the strip, seen as thin dark lines.

## Inside

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Main board, battery side | outline, 160 small parts, coils, cans, chips, lettering, in place | V1116 131102, V1116 131940, V1108 115108 | SCALED |
| Main board, display side | 243 small parts, two GLACIER chips, two memory chips, UCB1100, connectors, lettering | V1116 130216 | SCALED |
| Heights of the parts | typical for each package | same, by their shadows and sides | ESTIMATE |
| Tracks and through holes | direction and density of the bundles, not each track | same | ESTIMATE |
| Processor, ROM | TMPR3902U, 9804YBI; OKI PIC31H and PIC31L | V1116 131940 | SCALED |
| Card cage, contact block, ejector levers, dummy cards | in place | V1108 115043, 115108, V1116 131102 | SCALED; thickness ESTIMATE |
| Black film | outline | V1116 131102 | SCALED |
| Battery frame, contacts, CR123A bay with its spring | in place | V1108 115108 | SCALED; depth from the cells |
| Main battery | 38.4 x 70.8 x 20.6 mm camcorder type, plain | the type is named in the teardown and on the box | size MEASURED for the type; which make is not known, so it carries no label |
| CR123A | 17 x 34.5 mm | standard cell | MEASURED; its print is made up |
| Speaker, its leads, seven black leads | place and run | V1108 115108, V1116 131102 | SCALED; the speaker's front ESTIMATE |
| Control board under the battery frame | 37.6 x 72 mm | only its plug shows | ESTIMATE |
| Display module | 118 x 86 mm, its back | only its ribbon shows | ESTIMATE |
| Back case inside: foam block, spring, moulded ABS+PC-FR | in place | V1108 115043 | SCALED |
| Walls, posts, ribs | 1.9 mm, 1.5 mm in the battery end | V1108 115043 | ESTIMATE |

What the GLACIER chips do is not published anywhere we found, so their note says that.

Corrected 26 December 2026, small things: OPTION buttons 0.3 mm shorter below the face, so that pressed 0.5 mm they stay clear of the bottom of their wells.
