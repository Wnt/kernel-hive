# Commodore CBM 8032 with CBM 8050 dual drive: sources

**A** = `ebay-2026-12-22/cbm-8032/178528807695`: the one unit that rules rear, plate, labels, badge and
keyboard (plate "MODEL NO. 8032", 117 V, white IEC inlet). **B** = `.../178431334057` (plate "8032-32 B",
same case, black inlet) gives the square rear view and the open case. **D** = `.../178513882848` is the
CBM 8050 (plate "DUAL FLOPPY, 8050M"). Manual = `open-sources-2026-12-22/cbm8032` (PDF).

Video frames = `video-frames/cbm8032` (origins in its LAHTEET.md), for comparison only.

Method: camera poses solved from 7 photos of A and B with one set of case corners (rms 1.1 to 2.4 px) and
from 5 photos of D (0.5 to 2.3 px). Scale of the 8032: 0.156 in contact pitch of the user port, checked by
the key pitch (19.08 against 19.05 mm). Scale of the 8050: published width 381 mm; the depth then comes out
as 364.5 (published 364). x right seen from the front, y back from the front lip, z up from the pan bottom, mm.

## CBM 8032

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Overall size | 448 W x 486 D x 414 H + 13 feet | solved poses A/01 03 07 08 B/01 08. The manual p. 208 prints 420 x 470 x 360, the rounded figures of the PET 2001; the photos contradict them | MEASURED |
| Cover profile (y, z) | lip (0, 42.2) (6.2, 60.9), deck to (196.8, 105.4), badge face to (205.6, 142), rear edge (485.8, 124); sides one plane x = 229.2 - 0.023y - 0.126z | same poses | MEASURED |
| Cover wall | 5 mm moulding, grey speckled inside | B/12 13 A/12; thickness | ESTIMATE |
| Opening cover to monitor | 195 x 105 with a rim | B/12 A/13 proportions | SCALED |
| Cover rear face | y 485, z 100.4 to 124; 5 Phillips screws at x 166.7, 83.3, 0 and mirror, z 107.5 | A/08 A/11 B/08 | MEASURED |
| Piano hinge | black, axis z 97, 29 knuckles of 12.7 mm | pitch A/11 B/09, length A/14 B/12 | SCALED |
| Base pan | 404 W, y 18.5 to 477, sloping front, walls 46 high rising to the hinge | A/08 A/17 B/10 11 | MEASURED, wall height SCALED |
| Side lugs of the pan | one a side, at the front, with an oblong hole | A/12 A/13 B/10 | SCALED |
| Rubber feet | 4, dia 27 x 13, x +-150, y 100 and 417 | A/17 | SCALED, height ESTIMATE |
| Bottom vents | 2 perforated fields 45 x 121 and 45 x 144 at x -45, y 139 and 290, drawn | A/17 | SCALED |
| Prop rod | bare rod lying in the pan on the left | PET 2001-8C 227642766648/16 (same system); none seen in A, B; it swings up 75 degrees to the cover | ESTIMATE |
| Monitor | front plane (165.3, 236.2, 413.8) to (196.8, 215.3, 159.1), rear (158.9, 477.9, 376.6) to (187, 475.3, 143.3) | poses | MEASURED |
| Monitor seam | front frame 22 deep, then a groove round top and sides | A/07 B/07 | MEASURED |
| Mask | black grained, cream border 20 at the sides, 9 above and below; smooth well 271 x 213, r 32 | A/03 B/01 B/05 06 | MEASURED |
| Rear vents of the monitor | slots 3.6 wide, pitch 9.69: 30 of 38.5; 9 + 9 of 51.5; 9 + 20 of 38 | counted B/08 and A/08 | MEASURED |
| Hump on the monitor rear | base 103 x 80, face 78 x 54, 48 deep, sunk label field | A/08 B/08 (depth where both agree) | MEASURED |
| Brightness control | white shaft in a dished recess dia 18.6, hole 9.5, shaft 4.8, x 54.8, 39.7 up | A/08 B/08 | MEASURED |
| Pedestal | x +-152, front y 251, four gussets x +-88 +-120, two screws x +-100 at the rear | A/10 A/11 B/08 | SCALED |
| Tube | 12 in, spherical glass of radius 500, apex 8.6 behind the mask plane, visible glass 250 x 198, raster 262 x 214, so that the 80 x 25 field of the picture measures 211 x 165 as on the lit machine | A/03 A/09 (points of lit text fitted in both; radii 500 to 800 fit about equally, rms 2 px) | sizes MEASURED, radius SCALED |
| Badge strip | black 374 x 32.6, upper corners cut (A has its left one square, B both cut); C= commodore, CBM (TM), Model 8032, computer (upright on A, slanted on B); uprights heavier than bars; places from the strip rectified in two photos | A/03 A/09 B/01 | MEASURED |
| Keyboard | 73 keys: 16 + 15 + 15 + 16 + space 9 U, keypad 11; pitch 19.05; row 1 74.7 below the badge edge | A/10 A/06 (fit rms 0.9 px) | MEASURED |
| Key legends | white wide gothic on top, shifted sign above, no graphics; slashed zero | A/10 A/06 B/05 | MEASURED |
| Cap height over the deck | 13 | A/06 A/10 | SCALED |
| Rear, from behind left to right | cassette edge 6 contacts, user port 12, IEEE-488 12, pitch 3.96; key slits after 2 / 1 + 10 / 2 + 9 | A/08 A/11 B/08 B/09 | MEASURED |
| Slots in the pan | x 141 to 194, 54 to 132, -33 to 43; z 2.4 to 20 | A/08 B/08 | MEASURED |
| Bridges between the slots | bare metal, 9 wide, one hole each | A/08 B/09 | MEASURED |
| Second cassette edge on the board's side | stays inside the pan; no opening in the pan wall seen | B/12 | MEASURED |
| Ground stud | screw with toothed washer and nut, x -42, z 22 | A/11 B/09 | MEASURED |
| Mains inlet | white IEC C14, x -115, z 28.5, two screws x -95 and -135.3 | A/08 A/11 | MEASURED |
| Fuse holder | black, x -153, z 24, stands out 20, slotted ivory cap | A/08 B/09 | SCALED |
| Mains switch | black rocker, upright, x -175.3, z 31 | A/08; same part as D/07 | SCALED |
| Other screws | x -84.8 z 25.5; x -193 z 25 | A/08 B/08 | MEASURED |
| Type plate | 66 x 45 with dark border: commodore, MODEL NO. 8032, REV., 117V 1.0A 60 Hz, SERIAL NO. (blank), MADE IN U.S.A. | A/11 | MEASURED |
| UL label | 53.5 x 34, 3 deg askew: LISTED, UL, 800J, BUSINESS EQUIPMENT | A/11 | MEASURED |
| Fuse label | 52.5 x 31, two languages, 1.6A 125V | A/11 | MEASURED |
| Caution and FCC labels | 59 x 23 and 90 x 22, below each other at the left end | A/08 | MEASURED |
| Monitor labels | WARNING HIGH VOLTAGE on the hump, CSA LR41532 52.5 x 33 on its sloping top, 3 from the rear edge | A/08 rectified, A/16 | MEASURED |
| Mains cords | C13 to NEMA 5-15 | not in the photos or video frames of a unit with an inlet; type follows from 117 V and C14 | ESTIMATE |
| IEEE-488 cable, computer end | card-edge plug: turquoise insert 57 wide, light grey hood 74 x 13.4 with an ear and a hole at each end, stepped neck, cable dia 9 out of the middle | video frames cables/pet-ieee-* (scale from the contact pitch) | SCALED, thickness ESTIMATE |
| IEEE-488 cable, drive end | stacking 24-way plug: beige hood 61.6 x 19.6, receptacle on its back, two dark thumbscrews 47 apart, cable out of the short end to the left seen from behind | video frames cables/ieee-24nap-*, ieee-kaksi-pinottuna-*, pet-ieee-pinottava-paa | SCALED, depth ESTIMATE |
| How the monitor shell comes off | straight back, 2 screws at the pedestal | seam A/07, screws A/11 | ESTIMATE |

## CBM 8050

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Overall size | 381 W x 364 D x 160 H + 6 feet | published 15.0 x 14.35 x 6.5 in; poses D/03 04 06 07 09 | MEASURED |
| Front frame | cream, 8.8 deep to the seam, open below; opening half width 151.5 at z 92.5, 156.5 at the foot | D/09 D/04 | MEASURED |
| Badge plate | black 314 x 47, half width 151 above, 157 below; C= commodore, CBM (TM), Model 8050, dual drive / floppy disk | D/09 D/01 | MEASURED |
| Drive faces | 2 of 140 x 80, 159.7 apart, drive 1 left, drive 0 right; proud of the pillar between them | D/09; video frame drives/8050-viistosti-edesta | MEASURED, 5 proud ESTIMATE |
| Slot, latch window | slot 137 x 10 at z 71, open into the drive; window 49 x 52, flap 42.5 x 18.6; one raised rim round both | D/09 | MEASURED, depths ESTIMATE |
| Lamps | `lamp_fd1` left, `lamp_fd0` right: green, drive active; `lamp_drive_power` between them: two colours, green = power on, red = disk error; unlit teal and dull brown | D/09 unlit, D/01 power lit yellow-green; User's Manual for CBM 5 1/4-inch Dual Floppy Disk Drives (320899, Oct 1980), "front panel" | MEASURED places; lit shades of the drive lamps and of the red ESTIMATE |
| Door latches `flap_fd0`, `flap_fd1` | Micropolis drive (lamp above the slot, by the manual's addendum 320967): the latch is pressed DOWN to clamp the diskette and springs up to open. Shut = low behind the sill (D/01 right), open = 14 mm higher (D/09, D/01 left). Without a diskette the real one stays open | the manual, steps 3 to 5; D/01 D/09 | travel SCALED; time 0.15 s ESTIMATE |
| Room behind the slot | 80 mm deep, dark: slide plate, hub and cone, guides, arm | D/01 right shows a black plate over the slot; the rest | ESTIMATE |
| Top vents | 4 rows of 70 slots, 1.5 x 13.2, pitch 4.48 | counted D/03 | MEASURED |
| Side vents | 2 rows of 70 slots a side, 1.5 x 12.8, pitch 4.51 | counted D/04 | MEASURED |
| Rear vents | 2 rows of 48 slots, 1.5 x 13.7, pitch 4.40 | counted D/07 | MEASURED |
| IEEE-488 socket | black 24-way receptacle: D-shaped block with a slot, 12 + 12 gold contacts in it, two hexagonal posts, x 96.5, z 120.5, flange 56 x 19, wide side of the block below | D/07; video frames ports/8050-takaa, levyasema-4040-ieee-liitin | MEASURED |
| Cover rear screws, hinge | 5 at x 151.7, 75, 0 and mirror, z 82.7; hinge below, 26 knuckles of 12.7 | D/07 | MEASURED |
| Rear of the pan | ground stud x 83.7 z 50; inlet C14 black x -92.4 z 29; fuse x -128 z 27; rocker x -150 z 30, label OFF RIEN; screws | D/07 D/08 | MEASURED |
| Labels | SHOCK HAZARD 74 x 12, CSA 49.5 x 30, fuse 50 x 30, plate 60 x 36 (serial left blank) | D/07 D/08 | MEASURED |
| Dealer sticker, scratches | not modelled | D/04 | - |
| Case behind the vents | slots 4 mm deep, black: a desk mate, not to be opened | - | ESTIMATE |
| Bottom | 4 feet 27 dia, grey, 6 high (published height 165 less the case of 159.5; the front ones are hidden behind the pan in D/09, which allows no more), front x +-98 y 48.5, rear x +-125.6 y 301; perforated field 194 x 79 at x 54 y 241.5, drawn; 4 rivets, 4 nuts, 13 round access holes, 4 with a screw in them | D/15, rectified by the corners of the pan; video frame case/8050-pohja agrees | SCALED |

## Inside

The computer alone; the 8050 stays closed. Photos were compared locally only; boards and labels are drawn from `layout.py`.
Drawings: Commodore 321449 (12 inch display, parts layout) and 8032051 sheet 3 (power supply), from the funet archive `cbm/schematics/computers/pet/8032`.

| Part | What | Source | Kind |
|---|---|---|---|
| Main board | "UNIVERSAL DYNAMIC PET, ASSY NO 8032089": outline, edge contacts, places of all chips, sockets, headers, cans; markings of the big chips and the RAM | A/12 A/13 A/14 squared up, B/10 B/11; assembly number read in B/11 | MEASURED |
| Tracks of its upper side | the visible bundles, not each single connection | A/13 B/11 | SCALED, simplified |
| Its solder side | pads follow the parts, tracks made up | none | ESTIMATE |
| Date codes of the 6502 and the 6545 | plausible, not read | none sharp enough | ESTIMATE |
| Heat sink with two TO-3 regulators | black angle beside the board, 7805 and 7812 | A/13 A/14 | places MEASURED, height SCALED (about 4 mm) |
| Transformer | four spacers, arched coil, label 320902-02 with the numbers of the tags | A/14; 8032051 | SCALED; stands 4.5 mm further from the side wall than measured, to let the prop rod pass |
| Box over inlet, fuse and switch | the plate under the transformer, folded up | 8032051; its edge in A/14 | SCALED; what is behind it ESTIMATE |
| Smoothing capacitor | Mepco/Electra 23000 uF, two straps | A/12 A/14 | MEASURED |
| Leads | colours and ends; the bundles are tied in the machine, here the wires run side by side | A/12 to A/15 | SCALED, simplified |
| Way of the monitor lead when the machine is opened | the cover stands up with the monitor still plugged in and the lead runs through the right end of the opening | A/12 | MEASURED |
| Order of taking the monitor apart (tube, plug, board) and the way of the plug down through the opening | the Commodore technical manual for the 8032 (zimmers.net, `Commodore_8032_Tech_Manual_new.pdf`) has part lists and circuit diagrams only, no order of work | none | ESTIMATE |
| Keyboard, back | one bare metal sheet, 12 black screws, header with 20 wires | A/12 | SCALED |
| Cover inside | grey speckle, ribs, opening with four nuts | A/12 A/15 B/12 | SCALED |
| Monitor board | outline and parts; white print | 321449; its solder side in A/12 A/15 | places DRAWING, heights ESTIMATE, tracks ESTIMATE |
| Place of the monitor board | front edge y 304, z 163 | pose of A/15 (rms 8.8 px, so good to about 8 mm) | SCALED |
| Picture tube behind the glass, yoke, socket, anode cup | usual shapes of a 12 inch 90 degree tube, fitted to the hump of the shell | no photo of an open 8032 monitor found | ESTIMATE |
| Plate and posts that carry the monitor board | plain plate | none; the four nuts are in A/12 | ESTIMATE |
| Prop rod | see above | none | ESTIMATE |
| Mains lead | plugs into the inlet, so it is not captive | A/08; 8032051 | MEASURED, lead ESTIMATE |
