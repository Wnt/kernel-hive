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
| Bench ends, plinths | black | 245 | SEEN, in deep shade |
| Power wedge: box, plates, supplies, tubes, brackets | read at a box radius of 1317, then scaled in plan to 1349 | Blu1, 241 | SCALED; depths behind the front parts ESTIMATE |
| Print on the power supply | as far as legible | `xmp-X-MP-Power-supplies.jpg` | READ; the line with the part number left out |
| Webs, insides of the bench | sheet boxes | 1975 manual for the principle | ESTIMATE |
| How panels come off | see `crayxmp.py` | none | ESTIMATE |

| View | Photo |
|---|---|
| ref_back | `xmp-Cray-XMP48-p1010241.jpg` |
| ref_ends | `xmp-Cray-XMP48-p1010245.jpg` |
| ref_panel | `xmp-Cray-XMP48-p1010244.jpg` |
| ref_wedge | `xmp-Cray-xmp-Blu1.jpg` (another machine: blue, two clear columns) |
