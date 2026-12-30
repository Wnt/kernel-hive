# ARM Evaluation System: sources

The station `armeval` shows a BBC Micro Model B with Acorn's ARM second processor. Computer, monitor and their leads are those of `bbc/model.py`; see `bbc/sources.md`.
This file covers the box, its inside and the Tube cable. `bbcmicro` has no box.

`S` = stumpie.com/armeval (photos 1262 top, 1263 name plate, 1265 rear, 1267 underside, 1269 and 1272 inside, 1273 processor, 1275 and 1276 labels). `CH` = Centre for Computing History, CH4617
(closed, open with the memory card, open without it). `WM` = commons.wikimedia.org File:Acorn-ARM-Evaluation-System.jpg (Peter Howkins, CC BY-SA 3.0). `HR` = Acorn OEM ARM hardware reference manual
0448,006 (August 1986; list of chips, links and connectors). `SM` = service manual of the 6502 second processor, `BR` = Acorn's brochure for the 32016 second processor: both use the same case
(both at chrisacorns.computinghistory.org.uk). Photos and manuals were only looked at: nothing is copied from them, all labels are drawn. The parts of the inside were placed from the straight `CH`
photo without the memory card, scaled by the pin pitch of the 40-pin chip and the memory columns (4.07 pixels a millimetre at board level; checked against 28- and 40-pin chip lengths).

## Box

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case, outer | 207 W x 346 D x 66 H mm, 74 with feet; stands at the right of the computer | BR (207 x 346 x 75 maximum, "to the right of a BBC Microcomputer") | MEASURED |
| Side profile | the BBC Micro's own | BR ("to match the BBC Microcomputer profile"), S 1262 | MEASURED by text |
| Parting line | 5 mm up at the front, 56 at the rear | S 1265 | SCALED rear, ESTIMATE front |
| Gap to the computer | 14 mm | - | ESTIMATE |
| Name plate | 162 x 27.5 mm, dark blue, across the bend of the lid; Acorn word and mark, "The ARM Evaluation System" in a bold Bodoni | S 1263, CH | SCALED; typeface the nearest free match |
| Rear film | 168 x 39.6 mm, black; every word on it | S 1265 | SCALED |
| Switch, fuse holder, cord | 28 x 32 mm rocker, 15 mm fuse cap, white cord through a round grommet | S 1265 | SCALED |
| Lamps | none on this box; the lamps of the set are those of the computer and the Cub, see bbc/sources.md | S 1265 and the pictures of the board show none | seen |
| Rear slots in the lid | two, 62 x 3.4 mm | S 1265 | SCALED |
| Rear recess | 87 x 9.5 x 16 mm, 19 slits | S 1265, S 1267 | SCALED; depth ESTIMATE |
| Underside | four feet, six holes, 12 slots, 84 x 60 mm opening, one lid screw | S 1267 rectified | SCALED, +-2 mm |
| Lid screws | two at the top of the rear film, one underneath at the front | S 1265, S 1267, SM 4 | SEEN |
| Label under the supply | Acorn, part 0831,113, inputs and outputs; serial and date fields left empty | S 1267, 1275 | SCALED |
| Mains cord and plug | white, BS 1363 plug | S 1265 for the cord | plug ESTIMATE |

## Tube cable

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cable | 40 conductors, 50.8 mm wide, grey with a red edge, grey plugs | S 1262, S 1267 | SEEN; width by the 1.27 mm pitch |
| Way out | through the opening in the floor | S 1267 | SEEN |
| Folds | two at 45 degrees, straight under both cases to the header marked "tube" | the header's place (`bbc/case.py`) and the opening's | ESTIMATE: no photo shows both machines joined from below |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Main board | 187 x 220 mm, 0148,000 issue 1, copper drawn freely round the real chips | CH, S 1269 | SCALED; tracks illustrative |
| Chips | 26 logic chips by number, type and place | CH, S 1269, S 1273; types and numbers HR | SCALED places, +-1 mm; some date codes ESTIMATE |
| Memory | 64 on the board and 64 on the card, 16 pins, TMM41256P-15 | CH, S 1269; 2 Mbyte each HR | SEEN |
| ARM | 84 contacts, purple ceramic, gold lid with maker's sign, 8625V, VC2588-0001 | S 1273 | SCALED |
| Its socket and clamp | 38 mm square, sprung steel frame with four slotted corners | S 1273 | SCALED; height ESTIMATE |
| Socketed chips | ARM, Tube chip, boot ROM, five programmed logic chips | HR, S 1269 | SEEN |
| Memory card | 170 x 102 mm on three nylon pillars, 64-way plug | CH with the card, WM | SCALED; height 19 mm ESTIMATE |
| Small parts | orange electrolytic, crystal, resistors, ceramic discs, tantalum beads | CH, S 1269, S 1273 | places SCALED, values ESTIMATE |
| Paper stickers | blank; the owners' numbers are left out | CH | SEEN |
| Power supply | across the front, upside down, under a steel sheet with six screws and the warning stamp; black tray | CH, S 1269, S 1267 | sheet SCALED; what hangs below its board ESTIMATE |
| Supply's solder side | free drawing | none of this one; a later Acorn supply of the same outline | ESTIMATE |
| Leads | red and black to the board; black sleeved mains lead in two grey clips; blue, brown and green-yellow cores | CH | SEEN; exact way ESTIMATE |

## Left out

- A disc drive: the system came on discs, but no photo or manual shows a drive that belonged to the set.
- The parts between board and case that no photo shows, such as ribs of the lower case.

## Order of the steps

Lid screws and board screws: SM 4 (same case). The memory card, clamp and socketed chips: HR and S 1269 to 1273. How the supply comes out is worked out from the photos (ESTIMATE).

Corrected 26 December 2026, small things: The computer follows bbc/model.py: clear strip corrected there; screw heads drawn with fewer hidden faces.
