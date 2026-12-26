# dps8_racks: Honeywell DPS 8/70M cabinets, sources and measures

Pictures are private references for comparison; none is in the repository, everything printed is drawn. Folder: `pilvi-refs/dps8/` (its README.md gives
page, author and licence of each file). `ref/muut-lahteet-2026-12-22/dps8/` was gone through too: 13 of its 19 pictures are the same files, the other six
are disc and tape units, a small picture of the terminal and sister models (6180, Level 68), not used here.

**What it is.** The "freestanding single system module" of the System Manual 58009906 (August 1982): I/O multiplexer, main memory unit with system
controller, CPU. The CPU cabinet follows front-01 (CPU B, plain blue panel). Three cabinets because the fronts of the others are carried by
front-06 (colour), front-04, front-05 and dwg-07.

**Scale.** Honeywell's DPS 8 Site Preparation Manual DU34-00 (January 1986), page 7-13, gives CPU66LA and CPU68LA as 1030 mm front, 826 side, 1854 high
(40.6 x 32.5 x 73 in). Pages 7-15, 7-16 and 7-18 give the same for the IMU, the IOM (IOU66LA) and the MMU66LB, and the note "Adjacent like frames may be bolted
together. If so, adjacent side panels are to be removed. Deduct 33 (1.3) for each panel removed." Below this is called DU34. The manual says CPU68LA, not WCPU68LA
(the name in the CPU Installation Manual 58009917 and the System Manual 58009906) and not "8/70M": that they are the same cabinet is INFERRED from the
model number and from the same drawing (doors, strip, latches, louvres, castors), not stated anywhere.
Its floor plan is to scale sideways and front to back (its own figures 395, 220, 125, 270 and 65 agree within 5 mm). The 826 runs between the
faces of the closed front and rear doors, and the end panels are drawn as deep; the hinge ends stand outside it. Louvre lips (1.3) are not in it either.
The photos (front-01, -02, -03, -05, -06, rear-01) had been solved together, cameras and cabinet at once, with the height taken as 1867, that of the sister 8/47.
SCALED below means that solution times 1854/1867 = 0.9930 (`K` in the layout file). It then gives a pitch of 963 +-23 and a depth of 808 +-16: the manual's
964 fits, its 826 is 18 more, just over the error.

Frame: x from the slit between the front doors, y from the face of the front doors, z from the floor, millimetres.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Height | 1854 | DU34 p. 7-13, `ref/open-sources-2026-12-22/dps8/mitat-cpu68la-du34-p065.jpg`; IOM and MMU p. 7-16, 7-18, `mitat-iom66la-du34-p068.jpg`, `mitat-mmu66lb-du34-p070.jpg` | MEASURED (manual) for CPU68LA, IOU66LA, MMU66LB; same cabinet as WCPU68LA inferred |
| Depth over the closed doors | 826; hinge ends 27 outside at either side | same pages, table and plan; photos 808 +-16 | MEASURED (manual) |
| Cabinet pitch | 964 = 1030 - 2 x 33 | same pages, table and note; photos 963 +-23 | MEASURED (manual) |
| Row width | 2958 = 3 x 964 + 2 x 33 (louvre lips add 3 a side) | same | MEASURED (manual) |
| Doors | 476 x 1673, z 134-1807, 50 deep | solution; depth from the section in dwg-05 | SCALED; depth ESTIMATE: the plan in DU34 draws the doors about 32 deep, perhaps only as a symbol |
| White trim, top | z 1823-1854, 12 behind the door faces | front-01, front-03; section in dwg-05 | SCALED |
| White trim, bottom | z 90-123, C-section | front-01; section in dwg-05 | SCALED |
| End panels | 33 thick, z 87-1854, 12 behind the door faces | thickness: DU34, note on p. 7-13; rest front-03, rear-01, front-05 | thickness MEASURED (manual); rest SCALED; the way it comes off ESTIMATE |
| Vents in the end panels | two columns of 71 slots, step 18.92, z 218-1561, y 122-365 and 461-704 | front-03, rear-01 (count by spatial frequency) | SCALED; 3/4 in (19.05) would be within the error |
| Door louvres | 24 slots of the same step, 248 wide, z 158-612 | front-01, front-02, front-03 | SCALED |
| Shape of a louvre | slot 29 % of the step; strip leaning out 1.3 at its lower edge on the doors, 3.2 on the end panels | slots seen black from above and below in front-03 and rear-01; hardly lighter than the door in front-01 | SCALED; lean and the duller paint of the door strips ESTIMATE, set so that they do not shine |
| Latches | 20 x 83 at z 1693, flush, divided near the lower quarter; dark grooves, widest at top, division and bottom | front-02 | SCALED; the faint light edge under a groove ESTIMATE |
| Louvres from inside | open: light shows between the strips | open-02 | seen; from outside a black sheet, drawn on one side only, stands for the dark inside |
| Strip on the free edge of the right-hand doors | bright metal, 38 wide, full height, seven dark screws, laps behind the left door | open-02 | seen; width and lap ESTIMATE; repeated on the rear doors: ESTIMATE |
| Box and two shallow ribs inside the right-hand front door | box 328 x 348 x 42, ribs 8 wide from z 635 to 1361 | open-02, a black-and-white photo | places by eye; the grey of the box ESTIMATE |
| Lower latch | same, z 198 | dwg-01, dwg-05 | ESTIMATE |
| Hinges | at each outer corner a plate on the door and one on the frame, 18 wide with a round end 27 before the door face; pin 18 before it, 20 in from the cabinet's edge | place: plan in DU34 (19 in, end 18 to 23 before the face); shape: front-02, front-03, front-01 | place SCALED from the plan; pin and thickness ESTIMATE |
| Roof grille | 26 slots front to back, 826 x 547, y 163-710 | 58009917 fig. 3-1, `muu-wcpu68la-58009917-p017.jpg`, count and extent measured in the oblique drawing | SCALED from a drawing; no photo |
| Castors, levelling pads | wheels 77, at x +-406, axle 120 behind the front door faces and, as all four trail the same way, 92 before the rear ones; pads 37 across at x +-463, 72 behind | plan in DU34: crosses at +-406 and 120, corner marks 38 across at +-463 and 51, read as castors and pads after fig. 3-1; front-01 shows a castor there | places SCALED from the plan; the pads' 72 instead of 51 keeps them behind the trim; wheel size ESTIMATE |
| Rear doors | the front doors mirrored, without strips | rear-01: louvres at the same places, latch near the slit | SCALED for the louvres; rest ESTIMATE |
| Strip plates | 467 x 85, z 1472-1557, 4 short of the door edge | front-01, front-02 squared up | SCALED |
| Rules, lamps, keys | see LAMPS, LINES, STOP, KEYS in the layout file, times K | front-01, front-02 squared up; order from dwg-08 to dwg-10 | SCALED |
| Strip words | OVERTEMP, TROUBLE, READY, NORMAL, TEST, AC PRESENT, POWER OFF/ON, ALARM RESET, CABINET SHUTDOWN | drawings of the operator panel; places from front-02 | SCALED |
| Lamp colours | two red, six green | front-01 | SCALED (one photo); all dark in the model, see "Lamps and parts that open" |
| CPU, IOM, MMU | outlined capitals in the DPS 8 face, 22.4 high | CPU: front-01, dwg-03; M and P: MSP in front-02; I and O drawn from the face | SCALED; I, O ESTIMATE |
| B red, 0 white | solid | B: front-01; 0: dwg-07, white in front-06 | SCALED; shape of 0 ESTIMATE |
| Blue panel, DPS 8 | 467 x 614, letters 74.8 high | front-01, front-02 squared up | SCALED |
| Honeywell, vertical | left out | dwg-07 to dwg-10 and DU34 p. 7-13 draw it on the CPU's left door; neither photo of such a machine, front-01 and front-05, shows it | - |
| Colours | door blue-black, warm white, blue | front-01 to front-03 by eye beside the photos | ESTIMATE |
| Configuration panels | CPU 328 x 356, IOM 328 x 585, SCU 248 x 467, syndrome 248 x 255 | dwg-08, dwg-09, dwg-10: words, boxes, switches; box and place on the door: open-01 | layout SCALED from the drawings; sizes ESTIMATE |
| Lamps on the SCU and syndrome panels | dark red | no colour picture | ESTIMATE |
| Maintenance connector plate | IOM, CPU: LOCAL and REMOTE lying one above the other; MMU: two upright slots, SCOPE GATE below | dwg-08, dwg-10; dwg-09 | layout from the drawings; size ESTIMATE |
| Switch settings | as the figures draw them | same | ESTIMATE |
| Power column, plenum, card cage, cable space | zones and heights | dwg-04; colours and look open-01, words dwg-12 | SCALED from a drawing not to scale: ESTIMATE |
| Interiors of the IOM and MMU | the CPU's repeated, other cards | open-01 shows an IOM door with the same column | ESTIMATE |
| Cards | five racks, edges and caps strewn at random | inside-01, open-01 | ESTIMATE |
| Rear: backpanel, wire-wrap, copper side strips, plenum | 308 x 1549 | inside-04, inside-05 | ESTIMATE |
| Timer in the power column | black box 104 x 72 | open-01 | ESTIMATE |
| Desk | 1200 x 850 x 720 | front-06 shows a white table top; legs invented | ESTIMATE |

Left out on purpose: the white tag under the keys and the coloured dots on the trim of front-01 (added by an owner), numbers of any kind. A Mainz version
would carry "Cii Honeywell Bull" with the tree and the Multics emblem on the blue panel (front-02): not modelled, as front-01 is the plainer American machine.

## Lamps and parts that open

Everything is dark and shut in the model. `<unit>` is `iom`, `mmu` or `cpu`; the three operator's panels are the same (dwg-08 to dwg-10, "Operators control panel (001)").

| Lamp | Where | Meaning | Source |
|---|---|---|---|
| `lamp_<unit>_overtemp`, `_trouble` | operator's panel, 1 and 2 from the left, red | as their words say | words and order dwg-08, dwg-09; colours front-01 |
| `_ready`, `_normal`, `_test`, `_ac_power` | 3 to 6, green; the last is AC PRESENT | as their words say | same |
| `_power_off`, `_power` | 7 and 8, green, over the keys POWER OFF and ON | the state of the power: by their place, no text tells | same; meaning INFERRED |
| `_confidence_a0..4` | regulator control panel in the power column, upper row (A1 A2 A0 A3 A4) | the rack's voltages are right: INFERRED from the word | dwg-12, open-01, where the outer two shine green |
| `_ac_on_power` | lower row, 1, red | AC ON | dwg-12; lit red in open-01 |
| `_low_air`, `_ot_shutdown` | 2 and 3 | low air pressure; shut down for heat | dwg-12; dark in open-01, red is an ESTIMATE |
| `_ot_reg`, `_ot_logic`, `_ot_24v`, `_ot_a0..4` | 4 to 11, OVER TEMP ALARM | which part is too hot | same |
| `_cont_reg` | 12 | CONT REG | dwg-12; lit green in open-01 |

The figure is the CPU's; open-01 shows the same panel in an IOM, and the memory unit is taken to have it too (dwg-09 draws the same column).

| Part | Opens | Room | Source |
|---|---|---|---|
| `door_iom` | 115 degrees on its left edge, with the configuration panel | 476 wide, reaches 0.45 m in front and 0.2 m past the row's end | dwg-08, open-01 |
| `door_mmu`, `door_cpu` | 90 degrees | reach 0.48 m in front | dwg-09, dwg-10 |
| `door_iom_right`, `door_mmu_right` | 90 degrees on their right edge, after the left door | reach 0.48 m in front | open-02 for the inside of a right door; the angle is an ESTIMATE |
| `door_cpu_right` | the same, 100 degrees, as in the opened cabinets; further it would cut into the end panel | as above | same |

The operator's panels hang on the right-hand front doors, and their eight lamps ride with them. The right door laps behind the left one, so the hall opens the left one first.
The small lamps of the SCU and syndrome panels, on the memory unit's left door, are drawn dark and are no lamps.

## Inside

What the version that opens (`dps8_racks_open.py`) adds. Photos: pilvi-refs/dps8 (inside-01 to -07, open-01, open-02).
"CPU manual" is the CPU Installation Manual 58009917 rev. E (August 1984), "system manual" is 58009906. inside-01 and -02 show this CPU: tags and connector
labels agree with figure 3-3 of the CPU manual, slot by slot. open-01 and inside-03 show one rack, whose door panel is an IOM's.

| Item | What is modelled | Photo or document | Kind |
|---|---|---|---|
| Zones V, B, A, W | power column 275 wide, plenum 91, boards 288, cable space the rest; all as offsets from the closed cabinet's constants | system manual figure 2-13, open-01 | SCALED |
| Doors | the twelve of the closed model; front 65, 90, 100 or 115 degrees, rear 90 and 100, so that neighbours and end panels clear | open-01, open-02; angles chosen | ESTIMATE |
| End panels | slide off 330 mm, at the ends of the row only | CPU manual: panels between bolted cabinets are left out | ESTIMATE (motion) |
| Board modules | five of 19 slots, A to U without I and O | CPU manual figure 3-3 | MEASURED (count) |
| Module and slot pitch | 317 and 15.875 mm (5/8 in) | open-01 for the module, 19 slots fill it | SCALED / ESTIMATE |
| CPU boards | 51 with names, 6 without (A3, no readable tag) | CPU manual figure 3-3; options ETCAK, ETDBA, ETDBH, ETDBD, ETDCX, ETDPX read off inside-01, -02 | MEASURED (places) |
| Board outline | 288 wide, two front tongues 113 and 108 x 22, stiffener, two gold traces at the left | inside-02, inside-03 | SCALED |
| Board depth | 510 mm | none; the room between front and backpanel | ESTIMATE |
| Board faces | first 62 mm with three rows of packages; the rest plain | inside-02, inside-03 for the front edge, nothing for the rest | ESTIMATE |
| Slot tags | last letters of the name, cream blocks on the right post | inside-02 | MEASURED (text), SCALED (26 x 11) |
| Free-edge connectors | 16: grey or cream block, blue top, bail, label with both names | inside-01, inside-02; figure 3-3. Sides where photo and chart differ (ETCAF/ETCAN): the photo | SCALED |
| Cables between boards | EISDM-EISDJ, ETCAB-ETMBG-ETCCU1, ETMBB-ETMPH; blue plug, clear cover, white tie | CPU manual figure 3-3 sheet 3 for the ends, inside-01 for look and route | MEASURED (ends) |
| Maintenance cable | ETCMP to the LOCAL TERMINAL connector | component locator of the CPU manual shows a harness to that plate; which connector is a guess | ESTIMATE |
| White cables at the foot of A2 | ten from a plug at the left, fanning out to the floor, six more down the right-hand post | inside-01, open-02 for look and route; the slot (A3 A), the count and the far ends are not seen | SCALED / ESTIMATE |
| Black bundles | from ETDPX, right hand, and from both sides of A3 slot A to the openings of the cable space | inside-01 | SCALED; which opening: ESTIMATE |
| Left out of the CPU | grey twisted harness over A0, blue plug at A0 slot Q | inside-02 shows them; their other ends are not seen | left out |
| Sheet metal of the column | bright bare sheet with a sheen, plenum a duller one | open-01, less its yellow cast; open-02 | ESTIMATE (gloss) |
| Regulators | VH1, VG1 slave, VF1 master: front plates | open-01, CPU power panel figure | SCALED |
| Regulator bodies | 195 wide, 300 deep, plain box; 225 to 285 mm out and 44 to the right | none | ESTIMATE |
| Other power panels | VJ1, VE2/VE1, VD1, VC1, S04 to S01 | system manual figure 2-13, open-01 | SCALED |
| Mains breaker, pressure switch with tan tube, conduit | about 74 x 80, 36 x 44, 20 across | open-01 | SCALED |
| Blower filter | screen in an aluminium frame, front and rear | open-01, inside-06 | SCALED |
| Blower | scroll 200 across, inlet ring 124, motor behind | system manual figure 2-13 for ring and place; body invented | ESTIMATE |
| Cable space | six openings WOC to WON, connector plate, duct, screened box | inside-03, open-01 for the named openings; pitch even | SCALED / ESTIMATE |
| Backpanel | pin field, yellow and dark twisted pairs, white lacing, red bus strips with screws and clamps | inside-04, -05, -07 | SCALED; wires drawn at random, three stretches of which two repeat |
| Rear plenum cover, warning labels, thumbscrews | 91 wide; labels without readable words | inside-04 | SCALED |
| Rear of the regulators | two aluminium bars each, three black straps to the bus | inside-04, inside-06 | SCALED; count of straps ESTIMATE |
| IOM boards | 8, 18 and 9 boards in A0 to A2, no names; A3 and A4 empty and open to the rear door | open-01, inside-03 | SCALED (places) |
| IOM board with lamps | seven red lamps on a white strip | inside-03 | SCALED |
| IOM cables | 10 from A1, 12 from the clear-covered plugs of A0 and A2, a light harness, three loops below A2; black and grey hoods; far ends vanish behind the duct | open-01, inside-03 for number and look; each course is drawn at random | SCALED / ESTIMATE |
| Memory unit | generic boards without names, power column as the CPU's | no photo or slot list found | ESTIMATE |
| Configuration panel harness | four wires from the panel to the post by the hinge | open-01 | ESTIMATE (colours, count) |

Simplified: the IOM and the memory unit share the CPU's power column, plenum and filter, in one piece; their backpanels are coarser and without loose
wire ends; their boards do not come out, except the IOM's board with lamps. Undersides of boards that stay are plain.

## Views and the photos they match

| View | Photo |
|---|---|
| ref_cpu_b | pilvi-refs/dps8/front-01-cpu-b-doors-closed-edthelen.jpg |
| ref_logos | pilvi-refs/dps8/front-02-logos-cpu-doors-mainz1186.jpg |
| ref_row_end | pilvi-refs/dps8/front-03-row-and-right-end-mainz1185.jpg |
| ref_rear_row | pilvi-refs/dps8/rear-01-row-and-end-mainz1191.jpg |
| ref_freestanding | pilvi-refs/dps8/front-05-freestanding-and-ends-cno.jpg |
| ref_row_colour | pilvi-refs/dps8/front-06-row-colour-systemx.jpg |
| ref_open (auki) | pilvi-refs/dps8/open-01-cabinet-front-doors-open-mainz1049.jpg |

open-02-cpu-doors-open-systemx.jpg has no view of its own: `ovilaatikko` (auki) shows the same door. Its site also had a Level 68; the README of
the folder takes this cabinet for a DPS 8, which is likely, not certain.

## Far version

Two draws: the baked silhouette, and a drawn sheet with the six strips, the blue panel and the black parts (door gaps, feet, hinge lugs). The gaps
are drawn 6.4 and 10 mm wide instead of 4 and 8 so that they still show from afar.

## Gaps

Straight front and rear photos, the roof grille, the left end, the lower latch, a hinge close up, a stated size that names WCPU68LA or the 8/70M.
