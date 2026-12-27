# Siemens SIMATIC IPC427C (cover printed SIMATIC MICROBOX PC): sources

Model: fanless box PC, order number family 6ES7647-7B, version with PROFIBUS/CAN (one DB9 marked FIELDBUS X3, one COM1).
Lies on its two DIN rail clamps, ports to the visitor, cover up. Its station is `qnx` (QNX Neutrino 6.5).
The box has no screen of its own, so none is modelled; the page shows the station's still picture.

Paths are in the private photo store, never in the repo. `man/` = `pilvi-refs/simatic/`, crops of Siemens' operating instructions 10/2010
(A5E02414743-03); `vid/` = `ref/video-frames/simatic/`; `pdf` = the vector pages of the same manual in `ref/open-sources-2026-12-22/simatic/`.
`ref/muut-lahteet-2026-12-22/simatic/` holds the pictures of the same manual again; the two sets were used side by side.
MEASURED = read from the vector drawing or a dimension; SCALED = from a squared-up photo; ESTIMATE = judged by eye.

## Which pictures show a 427C

| Picture | Proof | Used for |
|---|---|---|
| man/*, pdf | manual of the IPC427C; plate on page 26 reads SIMATIC IPC427C | everything |
| vid/ RsKiuGanJd4 | rating plate reads SIMATIC IPC427C, 6ES7647-7BJ40-4AB0 (variant without fieldbus) | cover, legend, case, place of the plate; not the port set |
| vid/ eR1hbt4Arvo | rating plate reads SIMATIC IPC427C, 6ES7647-7BD21-0AX0 | general form |
| vid/ qQuZPwIu-B8 | order number 6ES7647-7BE30-0DB0, same 7647-7B family as the plate in the manual | rear grille |
| vid/ 81aYDuBjrMw | no plate visible, model not proven | not used |
| vid/ -L_bwgaoeM8 | sister model IPC427D | not used |

## Parts

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Case | 262 x 133 x 45 mm sheet, 46.5 with the cover | man/drawing-01 (the 118 mm label there is wrong, see its README), pdf p. 108 | MEASURED |
| Sheet thickness, folds | 1.5 mm; radius 2.5 front, 3 sides | pdf p. 108 | MEASURED |
| Front and top slots | 4 mm wide, pitch 6; every slot at its own place; round corners 0.9 mm | pdf p. 108-109, man/ports-01, ports-04, leds-01 | MEASURED; corner radius SCALED |
| Side slots | 20 a side, 4 x 10 | pdf p. 108, man/front-01 | MEASURED |
| Rear panel slots | 42 columns, rows 31-41, 19-29, 7-17 mm; small rows by the CF cover | vid/ports qQuZPwIu-B8, man/top-01 | SCALED |
| Rear lugs, window in the top frame | 4 lugs 14 mm; window 241 x 93-96; five threaded holes in the front rail, one in each side rail, five and two plain ones in the rear rail | man/inside-07 | SCALED; open or closed lug openings: no photo settles it, ESTIMATE |
| Power switch | rocker 7.3 x 14.8, symbols | pdf p. 108, man/ports-04 | MEASURED, tilt ESTIMATE |
| 24 V inlet | green 2-pole header with two brass inserts | pdf p. 108, man/ports-04, ports-05 | MEASURED, depth ESTIMATE |
| Earth symbol, PE screw | circle 9 mm; yellow chromate Torx 8 mm | man/ports-01, ports-06 | MEASURED / SCALED |
| Screws of the case | Torx, head 4.8 mm, low, dull zinc | man/ports-01, ports-09, vid/case RsKiuGanJd4 0 s | SCALED from the 6 mm slot pitch; head height ESTIMATE |
| DVI-I | 24+5 contacts, greenish nickel shell, cream insert, hex posts (7.5 mm long: ESTIMATE from man/ports-09) | pdf p. 108, man/ports-01, ports-07 | MEASURED; colours SCALED |
| USB | 4 type A, tongue in the upper half | pdf p. 108, man/ports-01 | MEASURED, inside ESTIMATE |
| Ethernet | 2 RJ45, latch step up, two light windows each, dark grey shield | pdf p. 108, man/ports-01 | MEASURED |
| COM1 / FIELDBUS X3 | DB9 male / DB9 female, five-contact row up | pdf p. 108, man/ports-01 | MEASURED; shell per DIN 41652 |
| Battery cover | outline, 8 holes, 2 pressed nuts, screw, faint BATT. | pdf p. 108, man/ports-09 | MEASURED |
| Battery cell | 14 mm teal cell, square at the lead end, white warning text, red and black leads to a white 2-pin plug | man/ports-09 | SCALED; depth and the route of the leads ESTIMATE, last lines of the text filled in |
| Black pad and clip behind the battery cover's holes | seen only as dark holes with a bright strip | man/ports-09 | ESTIMATE |
| Stickers on the network socket cans | yellow SIEMENS/TESTED, blue with SIEMENS in white; dark grey can with "A84" over the USB sockets | man/leds-01, inside-07 | SCALED |
| Status lamps | 4 light pipes PWR, WD, SF, RUN/STOP, unlit, flat ends 0.6 mm proud | pdf p. 109, man/leds-01, ports-07 | MEASURED, height ESTIMATE |
| Cover | 258.6 x 117, corner 2.4, six Torx screws sunk in 6.4 mm holes, two 3 mm holes | pdf p. 109, man/ports-01 | MEASURED; that the 6.5 mm circle is the sink: ESTIMATE |
| SIEMENS plate | 30 x 8 mm, letters drawn from the outline | pdf p. 109, man/front-01 | MEASURED |
| Teal band | x 71-124 | man/front-02; the RsKiuGanJd4 and qQuZPwIu-B8 units have it at about 65-118 | SCALED |
| SIMATIC MICROBOX PC | 6 mm capitals reading upwards, own drawn alphabet | vid/case RsKiuGanJd4 0 s | SCALED; letter forms ESTIMATE |
| Port legend | lines, text and 14-tooth heat sink line | vid/case RsKiuGanJd4 0 s, man/front-01; the drawing puts its left edge 12 mm further left than the photos | SCALED |
| Rating plate | 112 x 21.5 mm, round corners 2 mm (ESTIMATE), on the right side, with the manual's own sample numbers | man/label-rating-plate, vid/logos | SCALED |
| Hot-surface triangles | one on the left side, two at the rear | man/front-01, rear-01, vid/ports qQuZPwIu-B8 | SCALED |
| COA label | left out | man/label-coa | - |
| Heat sink | 13 fins, pitch 7.32, full depth | pdf p. 108, man/ports-01 | MEASURED, web ESTIMATE |
| Screws and holes in the underside | eight plate screws: pairs at y 118-120 and 41 mm, 118-120 and 9-10 mm from the port side; four corner holes | man/rear-01, rear-03 | SCALED |
| DIN clamps | profile with hook and spring lip, two diagonal screws | pdf p. 109-110, vid/logos RsKiuGanJd4 10 s | MEASURED |
| Spring lip of the clamps | double ridge over the full 50 mm, 12.6 mm deep, dimple, two dark arcs | man/rear-01, rear-03 | width and depth SCALED; dimple and arcs ESTIMATE |
| CF cover | turns 180 degrees round the black plug | man/top-01, top-02, manual p. 70 | SCALED |
| Main board, supply, memory, PC/104, CF socket | places in plan | man/inside-07 | SCALED; heights ESTIMATE; tracks and tiny parts invented |
| 2.5 inch drive | 70 x 100 x 9.5 mm in a holder; stepped bare lid, neutral label without maker, model or serial number; label on its rear end | man/inside-06, top-01 | SCALED; place in the bay and label text ESTIMATE |
| Dark walls under the top frame | thin black sheets that stop daylight between the grilles | none: an aid, not a part | invented |
| USB strain relief | left out: an accessory, not on the unit in man/ports-01 | man/ports-07 | - |
| Monitor shown beside the box | HP L1950g of 2008, `mon_l1950g`, at (-432, 0, -60) mm, turned 0.2 rad | `dc5800.sources.md` | a stand-in of the period chosen for the hall, NOT a documented monitor of the box, which has no screen of its own |
| Keyboard, mouse, video and USB leads | a stand-in set of its own unit, `set_simatic`, standing with the box; the box itself is unchanged | `set_simatic.sources.md` | see there |

## Lamps and parts that open

Code: `simatic_live.py`. All lamps are dark in the model; the hall lights them. Pages are those of the IPC427C manual.

| Lamp | Place | Meaning (manual) | Colour when lit |
|---|---|---|---|
| `lamp_power` | PWR, left pair, by the cover | p. 23: supply voltage available | green |
| `lamp_wd` | WD, in front of it | p. 23: watchdog running green, time expired red, off when not used | green, red |
| `lamp_sf` | SF (also user lamp L1), right pair, by the cover | p. 23: group error, set by a controller program | red |
| `lamp_run_stop` | RUN/STOP (also L2), in front of it | p. 23: RUN green, STOP yellow, set by a controller program | green, yellow |
| `lamp_lan_speed_0`, `_1` | network sockets, left window (LED 1) | p. 118, 119: off 10, green 100, orange 1000 Mbit/s | green, orange |
| `lamp_lan_active_0`, `_1` | right window (LED 2) | p. 118, 119: connected, flashing with traffic | yellow |

The colours are the manual's words; the exact shades are ESTIMATE, no photo shows a lamp lit. No network cable is modelled, and the station runs no controller
program, so only PWR has a reason to be lit.

| Part | How it opens | Source |
|---|---|---|
| `door_card` | the slotted plate over the CompactFlash slot turns 180 degrees counter-clockwise, seen from behind, round the black plug, without tools; behind it the socket of the closed model | manual p. 70, man/top-01, top-02 |

The small bright button beside the plug was made 0.25 mm lower, so that the plate passes over it. Time of the turn: ESTIMATE.
The box has no disc drive to the outside. The battery cover, the cover and the rear panel need tools and stay shut here.

## Inside

The open version (`simatic_open.py`, `simatic_boards.py`, `simatic_layout.py`, `simatic_inart.py`) replaces the simplified inside of the closed model.
Board: the one in the manual of the IPC427C, 10/2010, photo on page 115. No revision number can be read in it; its square code is drawn as a pattern without meaning.
Order of the steps: manual pages 63 (six T8 screws, cover), 79 (battery with its holder), 73 and 77 (rear panel with four screws, then the disk in its holder) and 64 (memory).
The manual stops there. That the port panel comes off next, then the supply, then the board, is read from the overlap of the sheets and screws: ESTIMATE.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Scale of the board photo | 5.83 px a mm at board height | man/inside-07 | SCALED; the PC/104 spacers come out 80.0 and 73.7 mm apart and 85.7 mm deep, as the standard has them; memory module 67.6 mm, PC/104 pitch 2.0 mm |
| Main board | 180.4 x 125 mm, upper face 25 mm above the mounting face | man/inside-07, inside-05; the network, USB and DVI openings of the closed model | places SCALED, height from the openings, outer edges ESTIMATE (hidden under the frame) |
| Chips, tantalum capacitors, coils, diodes, header | 17 chips, 15 capacitors, 2 power coils | man/inside-07, inside-01, inside-03 | places SCALED, heights ESTIMATE; PLX, 1R4N, 0R7N read from the photo |
| Small parts | about 650 solder joints, 450 plated holes and 155 bodies, each at its own place | read off man/inside-07 | SCALED; values not known |
| Tracks | main bundles and copper areas | man/inside-07 | followed roughly; under the front frame ESTIMATE |
| Memory | Micron MT8JSF12864HY-1G1D1, 1 GB, in its socket with two clamps; pink pad below | man/inside-01, inside-02, inside-07 | SCALED; date and code left out |
| PC/104-Plus connector | 4 x 30 ways, pins through the board | man/inside-03, inside-05, inside-07 | SCALED, height ESTIMATE |
| CompactFlash socket | feet, free pins, bracket and ejector lever | man/inside-04, inside-07 | outline SCALED, height ESTIMATE |
| Board screws | 2 with springs, 4 hexagon spacers, 2 yellow edge screws | man/inside-01, inside-03, inside-07 | places SCALED |
| Processor, graphics hub, I/O hub | under the board | manual p. 116 names a Celeron M or Core 2 at 1.2 GHz, GM45 and ICH9M | ESTIMATE: the processor between the sprung screws and under its field of capacitors, the hubs under the two other fields of plated holes; sizes from memory of those packages |
| Inner face of the heat sink | plain, with two raised pads, posts and two side tabs | none | ESTIMATE |
| Bodies of the sockets | blocks behind the closed model's shells | slots in man/inside-07, leds-01 | ESTIMATE; COM1 hangs under the board because its opening is lower than the board |
| Power supply | Ptronic, Siemens A5E02083152, 60 W; label wording from the photo | man/inside-07, inside-03 | places SCALED, heights ESTIMATE; parts behind the ports from man/ports-04 |
| Power lead | 12 leads, 3 mm pitch | man/inside-03, inside-07 | SCALED; where the leads meet the supply's board ESTIMATE |
| Disk and holder | as in the closed model, now two parts | man/inside-06 | SCALED; undersides ESTIMATE |

Not used: the frames of the later IPC427D (`sisar-427d-*`). It has another port panel and another board, so nothing in them is proved for this model.
Looked for and not found: a better straight photo of the board. A thread in Siemens' support forum (post 1140391) is said to have photos of an opened unit; it answers 403 to tools.
Known gap of the closed model that shows here: the top frame's window has no notches for the two yellow screws at its right side.

## Views that match a photo

| View | Photo |
|---|---|
| ref_ports01 | pilvi-refs/simatic/ports-01-profibus-callouts-oi-p020.jpg |
| ref_ports04 | pilvi-refs/simatic/ports-04-power-switch-oi-p022.jpg |
| ref_ports09 | pilvi-refs/simatic/ports-09-battery-compartment-oi-p079.jpg |
| ref_front01 | pilvi-refs/simatic/front-01-oi-p013.jpg |
| ref_leds01 | pilvi-refs/simatic/leds-01-oi-p023.jpg |
| ref_top01 | pilvi-refs/simatic/top-01-cf-cover-oi-p070.jpg |
| avoin_ylhaalta (case file, `auki`) | pilvi-refs/simatic/inside-07-board-overall-oi-p115.jpg (turned half round) |

ref_front01 and ref_top01 roll the camera, because the photos show the unit upright and upside down.

## Checked again on 26 December 2026

| Detail | Now | Source | Status |
|---|---|---|---|
| Unlit status lamps | dark grey, without the earlier pink tone | photo of the lamps (`leds-01`) | tone by eye, ESTIMATE |
| Zinc of the case | a little lighter and less metallic | `ipc427c-paalta`, `ipc427c-pysty` frames | tone by eye, ESTIMATE |
| Keyboard, mouse and display | silver and black follow the HP dc5800 set | see `dc5800.sources.md` | tone by eye, ESTIMATE |
