# crayxmp: CRAY X-MP/48, sources and measures

Pictures are private references for comparison; none is in the repository, everything printed is drawn. Folder: `muut/kuvat/crayxmp/` (its
LAHTEET.md gives page, author and licence of each file; below only the file names).

**What it is.** The CRAY X-MP/48 of the EPFL in Lausanne as it is displayed: mainframe only, blue and yellow, one column and one power wedge under
clear covers. Main photos: `xmp-Cray-XMP48-p1010241.jpg` (241), `-p1010244.jpg` (244), `-p1010245.jpg` (245). What the reflections hide in the
power wedge comes from another machine with the same wedge, `xmp-Cray-xmp-Blu1.jpg` (Blu1); its labels are left out. Left out too: I/O Subsystem,
SSD, bridge, a paper sticker and loose tape.

**Manuals.** HR-0065 = CRAY-1 M Series Site Planning Reference Manual (same frame family); 1975 = CRAY-1 site planning manual; HR-3005 and the 1985
brochure = X-MP. No site planning manual of the X-MP itself was found.

**Scale check.** Cameras of 241, 245, 244 and Blu1 were solved with the height fixed at 1956. An amateur drawing (`xmp-XMP-Plan.jpg`) says height 190 cm and
diameter 251.5 cm; both disagree with the manual and the photos and were not used.

| Size | First | Second | Difference |
|---|---|---|---|
| Corner radius of the front covers of the bench | 241: 1396 | Blu1: 1374 | 1.6 %; 1385 used |
| Corner radius of the seats | 241: 1421 | Blu1: 1374 | 3.4 %, over the limit of 3 %; mean 1397 used |
| Corner radius of the clear wedge | 241: 1380 | Blu1: 1317 | 4.7 %, over the limit; mean 1349 used, ESTIMATE within about 30 mm |
| Corner radius of the doors | 772 | 752 | 2.6 %; 762 used |
| Inner corner radius of the C | 245: 271 | 244: 280 | 3.3 %, just over the limit of 3 %; 275 used, ESTIMATE within about 5 mm |

Frame: axis of the C, floor, millimetres; phi from the front (-y) toward +x.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Height | 1956 (77.00 in) | HR-0065 fig. 4-1, 5-1 | MEASURED (manual, CRAY-1 M; taken over to the X-MP) |
| Seat height | 479 at the crown, about 446 at the edges; manual 483 (19.00 in) | HR-0065; shape from 241, 245 | MEASURED (manual), modelled 1 % lower |
| Bench | seats 1397 to the corners, front covers 1385, foot 1373 | 241, Blu1, table above | SCALED. HR-0065 gives 75.50 in over 90 degrees = 1356 for the I/O cabinet IOC-1, 3 % less; it is not the mainframe |
| Column ring, doors | R 762, twelve of 22.5 degrees | 241, Blu1; count from brochure and `xmp-XMP-Plan.jpg` | SCALED |
| Doors | 289 wide, z 449-1956, hollow by 14 (read 8 and 21) | 245, 241 | SCALED; depth of the hollow ESTIMATE |
| Panels inside the C | R 275, flat, frames 20, yellow | 244, 245 (five seen) | SCALED; the other seven ESTIMATE |
| End cabinets | corner R 739 and 280 at 146.25 degrees; flank 149 | 245, 244 | SCALED |
| Control panel | opening 310 x 119, lamps, switches, legends | 244 | SCALED; words read; the bent right edge is drawn straight |
| Black cover plate | 184 x 320, z 1048-1368 | 245, right hand end; other end from `xmp-XMP-Plan.jpg` | SCALED; the left one ESTIMATE |
| Name plate | same frame as the control panel; CRAY / RESEARCH, INC. / X-MP | `xmp-PR-XXXX-CRAY-XMP-Proof-Transpa.jpg`; letters `vtkk-Image-5.jpg`, `xmp-Image-3.jpg` | ESTIMATE: no photo shows this end of the EPFL machine |
| Colours of the doors | from phi -135: B Y B Y B open Y B Y B Y B | 241 (seven), 245 (three) | SEEN there; which column is which and the rest ESTIMATE |
| Roof | a plate for each column, screws at the seams | `xmp-PR-XXXX-CRAY-XMP-Proof-Transpa.jpg` | SCALED; screw size ESTIMATE |
| Module stack | 72 modules, 144 edges, z 483-1899 | 241 (144-149 counted) | COUNTED; height SCALED; loose wires simplified |
| Seats, front covers | two seats to a wedge of 45 degrees, sewn middle | 241, 245 | SCALED; crown and wrinkles ESTIMATE |
| Front edge of the seats | swells 5 mm out between the corners; lid's edge about 24 high | 241, Blu1 | by eye; amount ESTIMATE |
| Blue of the seats | the same family as the blue doors | 241 | by eye; the photos differ in light |
| Stack: red sleeves, white wires, two dark cords | sleeves of uneven length at both sides, wires hang in a bow | 241 | SEEN; single pieces invented |
| Bench ends, plinths | black | 245 | SEEN, in deep shade |
| Power wedge: box, plates, supplies, tubes, brackets | read at a box radius of 1317, then scaled in plan to 1349 | Blu1, 241 | SCALED; depths behind the front parts ESTIMATE |
| Wedge: open frame with a brass lug, loom at its corner, two braided hoses, black valve body, dark rear wall | | Blu1, 241 | SEEN; depths and hidden ends ESTIMATE |
| Print on the power supply | as far as legible | `xmp-X-MP-Power-supplies.jpg` | READ; the line with the part number left out |
| Webs, insides of the bench | sheet boxes | 1975 manual for the principle | ESTIMATE |
| How panels come off | see `crayxmp.py` | none | ESTIMATE |

| View | Photo |
|---|---|
| ref_back | `xmp-Cray-XMP48-p1010241.jpg` |
| ref_ends | `xmp-Cray-XMP48-p1010245.jpg` |
| ref_panel | `xmp-Cray-XMP48-p1010244.jpg` |
| ref_wedge | `xmp-Cray-xmp-Blu1.jpg` (another machine: blue, two clear columns) |

## Lamps

| Lamp | Where | Meaning | Source |
|---|---|---|---|
| `lamp_lpn_<cpu>_high`, `_low` | control panel on the right end cabinet: a pair marked LPN over the ENABLE and IDLE switch of each processor; CPU 2 and 0 above, 3 and 1 below; red | logical processor number of that processor in two bits: INFERRED from the letters and from there being two lamps for four processors; that the left one is the higher bit is an ESTIMATE | 244 (place, count, colour, words) |

They are dark in the model; in 244 the machine is off and the lenses only catch the light. No other lamp was found on the mainframe.
Nothing opens for a visitor: the doors, seats and covers of the X-MP are lifted off, not swung, and no photo shows one half open. The opened version takes them off.

## Inside

The version that comes apart: `crayxmp_open.py`, `crayxmp_inside.py`, `crayxmp_slots.py`, `crayxmp_inside_art.py`. No photo shows the EPFL machine open but for its two
clear covers. The insides therefore come from sister machines of the X-MP family: the Kiel machine (`kiel-*.jpg`), two machines in Cray's own
rooms (`xmp-P1-image0000365A.jpg` = 365A, `...370A` = 370A, `...420A` = 420A) and one module photographed from all sides (`xmp-XMPboard-1` to `-4.jpg`). Which modules, empty
shelves and wires stood in which column of the EPFL machine is not known: ESTIMATE.

| Item | What is modelled | Source | Kind |
|---|---|---|---|
| Module | two copper plates 9.83 mm apart, a board on each face | `xmp-XMPboard-3` (plates 8.5 to 9.5 apart), pitch of the closed model | SCALED |
| Boards | 152.4 x 203.2 mm (6 x 8 in) | proportion 0.75 in `xmp-XMPboard-1`, `xmp-xmpboard2.jpg`; the 6 x 8 in are taken as the scale | ESTIMATE of the scale; everything else on the module SCALED from it |
| Copper plate | 173.4 x 210 x 3.2 mm, tab 110 x 19, step at a rear corner | `xmp-XMPboard-1`, `-2`, flat scan `xmp-xmpboard2.jpg` (173.8) | SCALED |
| Chips | 80 on the face "2BIA", 94 on "2BID", places read one by one | `xmp-XMPboard-1`, `-2` | SCALED; heights ESTIMATE |
| Markings of the chips | five real kinds, dealt out in turn | `xmp-XMPboard-1`, `-4` | READ; which chip carries which: ESTIMATE |
| Tracks, pads, small discs | free-hand in the manner of the photo | `xmp-XMPboard-1`, `-4` | ESTIMATE |
| Inner two boards of the module | the pictures of the two outer ones again | none | ESTIMATE |
| Bare copper under the lifted board | plain sheet | none | ESTIMATE |
| Front and rear connectors | black with ribs, two bridges with screws; cream with gold pins in groups | `xmp-XMPboard-1`, `-4` | SCALED; number of ribs and pins ESTIMATE |
| Contact arms | black left, white right, metal lug, L-shaped | `xmp-XMPboard-1`, crop of the arm; in place `kiel-12` | SCALED |
| Posts and block between the plates | four posts | `xmp-XMPboard-3` (two seen on one side); its connector block is left out | SCALED, other side ESTIMATE |
| Stamp on the copper tab | left out: may be a serial number | | |
| Full column | tabs with two bright clips, arms, red plugs | `kiel-12`, `kiel-13` | SEEN; 144 plates as in the closed model |
| Shelves | one for 4 plates (36 a column), 8 empty ones shown | `kiel-13`: 4.1 plates a shelf, `kiel-12`: 4.0, 365A: 4.4 | COUNTED; that they stand in this column ESTIMATE |
| Shelf plate, finger blocks at the sides | open frame with a lip | `kiel-12`, `kiel-13` | SEEN; depth and thickness ESTIMATE |
| Connectors of the chassis at the back of a slot | plain black strips | none | ESTIMATE |
| Plate with the warning label at the foot of a column | hung before the stack | `kiel-13`, 420A | SEEN; height reduced to fit, text under WARNING not legible: bars |
| Floor of the columns, dark front under it, dark wall behind the wires | plain sheets | none | ESTIMATE |
| Bays inside the C | one a column, bright rails, ladder openings every 90 mm | 370A (90 mm), `kiel-10` | SCALED; depth of the ladder ESTIMATE |
| Wire mat | pale blue and dark twisted pairs, white and orange bundles, black cables from below, ties, a loop of black cable | `kiel-08`, `kiel-10`, 370A | SEEN; drawn, not wire for wire |
| Frame of an inner cover comes off with its sheet | | bays without frames in 370A, `kiel-06` | SEEN; way of fixing ESTIMATE |
| Power supplies under the seat | the clear wedge once more; low by 2 % and narrow by 5.5 % to clear the seat | `xmp-X-MP-Power-supplies.jpg`, `kiel-13` | SEEN; the same set in every segment ESTIMATE |
| Blue fan box with honeycomb front | right upper corner | `xmp-X-MP-Power-supplies.jpg`, `kiel-18` | SCALED by eye |
| Board under the cushions | black sheet | none | ESTIMATE |
| Order and ways of the parts | doors and covers off first | bare machines in 420A, 365A, `kiel-11`; module drawn out by hand `kiel-19`, `kiel-11` | the module's way SEEN, the rest ESTIMATE |

| View | Photo |
|---|---|
| power supplies under the seat | `xmp-X-MP-Power-supplies.jpg` |
| columns | `kiel-13.jpg`, `kiel-12.jpg` |
| module in its layers | `xmp-XMPboard-1.jpg` |
| wire mat | `kiel-10.jpg`, `kiel-08.jpg` |
