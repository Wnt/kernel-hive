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
