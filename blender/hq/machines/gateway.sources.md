# Gateway 2000 P5-133 (stations win95, tinycore, slackware, magiccap; id `gateway`): what each detail is modelled from

Code: `gateway.py` (materials, cables, layout), `gateway_case.py` (front, cover, chassis), `gateway_rear.py`, `gateway_monitor.py`, `gateway_kbd.py`,
`gateway_legends.py`, `gateway_mouse.py`, `gateway_cables.py`, `gateway_art.py`, `gateway_live.py` (lamps and parts that open). Photos and video frames are private references: named here by path, neither in this repo nor on any page.

Short names: **A** = `ebay-2026-12-22/gateway-2000/128246203072/` (P5-133, model BATC: the main reference), **B** = `.../128103635809/` (same model
without its bezel), **K** = `.../377629008434/` (AnyKey 2194002), **V** = `video-frames/gateway/` (frames; numbers are minutes and seconds).

SCALED = measured from a photo through a camera fitted to known points. d = distance below the tower's top, u = distance from its left edge seen from behind.

## Which photo shows what

| Photo | Evidence | Verdict |
|---|---|---|
| A | badge P5-133, label BATC, FCC ID HWYTHP5133BATC; its label is dated January 1997 | the model for the tower |
| B | same label and sheet metal; dated October 1996 | second view of the chassis and cover |
| V `case/p5-133-*`, `ports/p5-133-*`, `logos/gateway2000-kilpi-intel-*` (6NbnhbTsYHc) | same control block, centre panel and plinth as A, but a taller case with three blank bays | SISTER UNIT: used only for the shape of the plinth |
| V frames Il7pNopDdBg, pH0l7hSetSc, GSyvpJM3KRk (P5-90, P120) | a different bezel; the sharp 4K rear (GSyvpJM3KRk 07m31s) has round fan grilles, a separate foot and another port layout | not used, neither front nor rear |
| V frames NClTCwIQpTY, yR_6b6o0G8Y (P5-133, small and blurred) | same control block; one has another main board with sound sockets | confirm the front; nothing measured from them |
| V frames LML7ln0M4iw | CrystalScan 14, PMV1448 | not used: the Vivitron is shown from the front, the rear and above, and is the display asked for |
| V frames sC6w4RWW9UI | Mouse Port Compatible Mouse 2.0A | shape of the mouse, see below |
| V frames 4mWpLEaEvR4 | plate MODEL: CPD-15F13, badge VIVITRON 1572 | the model for the display |
| `ebay-.../168616216838/`, `860104760965`, `358721333949`, `820380594475`, `840242436718` | 486 towers, other models; CrystalScan 1572FS display | not used, except the wording of the GATEWAY2000 letters |

## Tower

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 178 W x 433 H (437.5 with bumpers) x 417 D | A 01, 04, 05, 06; scale from the 5.25 in and 3.5 in drive fronts and the slot pitch | SCALED |
| Bays | blank 5.25, CD-ROM, 3.5 floppy between two fillers, blank 5.25 | A 01 | counted, SCALED |
| CD-ROM drive | tray door, COMPACT disc mark, phones jack, volume wheel, lamp, eject button, emergency hole | A 01 | SCALED; depth of parts ESTIMATE |
| Floppy drive | 3.5 in, slot with flap whose middle is thicker and hangs lower, hollows sloping in above and under it, lamp, eject button | A 01, B 01 | SCALED; depth ESTIMATE |
| Control block | reset and power buttons in dishes, two small lamps, badge | A 01; V 6NbnhbTsYHc 00m01s | SCALED; depth of the dishes ESTIMATE |
| Badge P5-133 | 29.6 x 29.5, silver-grey, sloping letters with a gilt edge | A 01 | SCALED |
| Badge G | 24.9 x 24.3, pale gold square, three strokes with dark lines between them | A 01 through a camera solved again on 26 December 2026 from the drives, buttons and badge P5-133 (left over 1.5 pixels, focal length left free); the letter's proportions agree with V `logos/` 6NbnhbTsYHc 00m16s. The earlier 18.7 came from a camera that stood too high | SCALED |
| Pentium sticker | 15.8 x 19.4, clear film printed in blue: hand-drawn letters in a swirl, sans "pentium" | A 01; drawing from V `logos/` 6NbnhbTsYHc 00m16s | size SCALED through the same camera (about 1 mm); drawn by hand |
| Centre panel and side recesses | panel 101 wide, bowed; on both sides a broad, almost flat wing that falls away only close to the panel | A 01; V `case/` 6NbnhbTsYHc 00m01s, 00m16s | outline SCALED, kind of slope SEEN; depth (13.6 at the panel) ESTIMATE |
| Plinth | raised bar 160 wide, bowed front; its top 400.5 below the top of the case, where the panel ends | top edge in A 01, same camera, within 1.5 mm; shape, and that the bar runs down to the lower edge, from V 6NbnhbTsYHc 00m01s, 00m16s | top edge SCALED; lower part SISTER UNIT, ESTIMATE for this case (answers request 78) |
| Cover | one shell over top and sides, joint 26.5 behind the front, four clip-on bumpers each side | A 04, 05; B | SCALED |
| Front plate behind the moulding | field of holes above, raised grille with a field that runs on past it to the right, two lamps, switch stem, four slots, three screws; notched strips, blank covers and fillers stay on the chassis | B 01, 05 | kind, order SEEN; places SCALED about 6 mm; colours and small slots simplified |
| How the cover comes off | straight back, 430 mm | no photo shows it in motion; B shows only the chassis | ESTIMATE |
| Underside | plain | no photo | ESTIMATE |

## Rear of the tower

| Item | Modelled | Source | Status |
|---|---|---|---|
| Power supply plate | blue-grey, 14 x 3 slots, arched top and bottom | A 06, 09 | counted, SCALED |
| Mains inlet | IEC C14 in a lozenge flange, two screws, three blades | A 09 | kind, count, order, place SCALED; pin detail ESTIMATE (standard connector) |
| Voltage switch | red slide, 115; sticker 115 VOLT | A 09 | SCALED |
| COM A, COM B | two 9-way male D-subs standing on end, the row of five to the right, hex posts | A 07 | kind, count, order, place SCALED; pin detail ESTIMATE (standard connector) |
| Keyboard, mouse | two 6-way mini-DIN sockets, key slot to the right, spring fingers | A 07 | kind, count, order, place SCALED; pin detail ESTIMATE (standard connector) |
| Printer | 25-way female D-sub on end, the row of 13 to the right | A 07 | kind, count, order, place SCALED; pin detail ESTIMATE (standard connector) |
| Pins and contacts, all connectors | how many and in which rows: seen in A 07 and A 15. Size, depth, shape and metal of the pins: taken from the standard connector. The video frames do not resolve the pins, and no pin is taken from them | A 07, 15 | layout SEEN, detail ESTIMATE (standard connector) |
| Port icons, letters A, B | drawn; direction of each checked beside A 07 | A 07 | SCALED |
| Blank plate | seven sprung tabs; bare tinned steel like the port plate and the slot covers | A 06, 07, 15 | counted, SCALED; metal by eye |
| Slots | seven, the first 281.9 below the top, pitch 20.32, port plate down to 268; graphics card in the third; the second cover has a raised oval, the others two fine ribs. In A the sixth has lost its cover: it is drawn closed | A 06, 15 | counted, SCALED |
| Graphics card | 15-way VGA, S-VID OUT (rows of 4 and 3, key above), COMP OUT (yellow phono); it was in A and shows on its icon label | A 15 | kind, count, order, place SCALED; pin detail ESTIMATE (standard connector) |
| Perforation | rows of 4 and 3 holes in turn | A 06, 15 | SCALED |
| Rating label | 100.7 x 23.5: GATEWAY 2000, INC., MODEL NO. BATC, INPUT 100-120/220-240 V, 50/60Hz, 4.2/2.3 Amp., UL marks, E143540, MLC, FCC ID, English and French text | A 06, 08 | SCALED; text read from A 08 |
| Lot label | the words LOT, SERIAL NO, MFG DATE only; numbers, date and bar code are left out | A 09 | SCALED |
| CE, icon labels | CE; network, display, joystick | A 06, 09, 15 | SCALED |
| Screws, eyelets | hex-head screws and pressed eyelets at the places in A; the row of small dimples in the sheet is left out | A 06 | SCALED |

## Display: Vivitron 1572 (Sony CPD-15F13)

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 368 W x 373 H x 384.5 D | Sony CPD-15SF1/17SF1 manual, specifications (manualsdir.com 629488, page 7); the plate's FCC ID is AK8CPD15SF1. crtdatabase.com lists 368 x 373 x 386 for CPD-15F13 | MEASURED (maker's figures for the Sony twin) |
| Glass, visible outline | 284.6 x 213.4, square corners (1.2) | proportions 1.34 from V 10m45s; size from Sony's maximum image, 285 x 213 | SCALED |
| Glass, sideways curve | radius 1200, 8.4 deep over the width | lower edge of the glass in V 08m55s, fitted camera: 1180 to 1240; upper edge, blurred: 990 to 1060 | SCALED, about 10 % |
| Glass, up and down | straight | Trinitron, aperture grille (same manual) | MEASURED (type of tube) |
| Lit picture | 270 x 206, black border 7.3 at the sides, 3.7 above and below, corners almost square (0.6) | V 12m35s shows the lower part lit: width as in Sony's standard image, lower border 3 to 4, square corners | width, lower border, corners SCALED; height ESTIMATE (upper edge is outside the frame) |
| Front moulding | three bands with two grooves, plan radius 25 at the corners, bowed like the glass, lower corners cut up | V 10m45s, 08m55s, 09m05s | SCALED |
| Control door | 204 x 26.5, six small dots; opens, see "Lamps and parts that open" | V 09m05s, 12m35s | SCALED |
| Power button, lamps | 20 x 13 button, two lamps, POWER SAVING | V 09m05s, 13m25s | SCALED |
| GATEWAY2000 | 71 wide, dark grey | V 09m05s, 10m45s | SCALED |
| VIVITRON 1572 | 37.6 x 11.7 | V 09m05s | SCALED |
| Vents in the top | 21 grooves (23 near the front), pitch 12.35, four rows of ten square holes | V 09m22s, 09m52s, 09m10s | counted, SCALED about 5 % |
| Hump behind the cap | 112 wide, right of the middle seen from the front | V 09m52s, 09m10s | SCALED |
| Rating plate | 147 x 77; serial number and date fields empty; the finest lines set from what can be read | V 09m35s, 09m22s | SCALED, small text partly ESTIMATE |
| Mains inlet, bar code label | IEC inlet in a dark recess; bars invented, number left out | V 09m22s | SCALED; inside of the recess ESTIMATE |
| Video cable | captive, beige 15-way plug: a block with cross ribs; ferrite 30 to 40 from the plug | V 09m22s, 09m35s | kind SEEN, sizes about 10 %; route ESTIMATE |
| Foot | bowed front edge, 222 wide | V 10m45s, 09m05s | front SCALED, rear part ESTIMATE |

## Keyboard, mouse, cables

| Item | Modelled | Source | Status |
|---|---|---|---|
| AnyKey 2194002 | case 511 x 195, 124 keys, four lamps, GATEWAY2000 with a gold G | K 01 to 06, ruler in the photo | SCALED by the ruler and the 19.05 key pitch; legends measured against that pitch in K 02, 05; Caps Lock is one key with a low shelf on its right (K 02) |
| Keyboard cord | straight grey cord, orange plug | K 01, 06 | SCALED |
| Microsoft Mouse 2.0, PS/2 | outline 111 x 66 | right side and front corners: V `mouse/ms-mouse-2-0a-pohja-*00m15s` (underside, nearly straight on); hollow and round rear, hidden by a hand there: `hw-refs/small-objects/mouse-b/ms-mouse-2-ps2.jpg` (seen from above, slightly oblique) | proportions SCALED about 3 mm, length ESTIMATE |
| Mouse, joints and print | joint across the shell 26 behind the front, down both sides to the lower half; gap between the buttons right of the middle, a ridge beside it; Microsoft under the left button | V `mouse/` 00m10s, 00m35s; the photo above | SCALED; the buttons' share of the length reads 15 % in the oblique photo, 25 % in 00m35s: 23 % is used |
| Mouse, height and side | 35 high at the hump, 19 at the front | by eye beside V `mouse/ms-mouse-2-0a-ylhaalta-*00m10s`. A camera fit was tried and failed: it gave no usable height | ESTIMATE |
| Mouse cord and plug | pale, slightly darker than the shell; round barrel plug with a groove | `hw-refs/small-objects/mouse-b/ms-mouse-2-ps2.jpg` (Mouse 2.0 PS/2). The taupe cord in V `cables/ms-mouse-2-0a-pistoke-*01m55s` belongs to the later 2.0A and is not used | kind and colour SEEN; sizes ESTIMATE |
| Routes of all cords | round the left of the display and behind the tower | - | ESTIMATE |
| Mouse, underside | plain; the real one has a ball ring, two foot strips and a label | V `mouse/ms-mouse-2-0a-pohja-*00m15s` | known, not modelled: it is never seen on the desk |
| Mains leads of tower and display | left out | - | - |

## Lamps and parts that open

Names as in `gateway_live.py` and `live_parts.json`. "Lit" is the colour given to the hall. All lamps are drawn unlit.

| Lamp | Place | Meaning | Lit colour |
|---|---|---|---|
| `lamp_power` | right lamp of the control block, beside the power button: A 01 | SEEN lit on a running P5-133: V `logos/p5-133-kilpi-lahelta-*01m20s`, `case/p5-133-etu-ala-*01m30s` | yellow-green, SEEN in the same frames |
| `lamp_hd` | left lamp, beside the reset button: A 01 | dark in those frames while the other is lit; that it is the disk's follows from there being only two, no manual page found | green body of the unlit lamp SEEN in B 01, 05; lit tone ESTIMATE |
| `lamp_cd` | drive front, left of the eject button: A 01, B 01 | busy: ESTIMATE, as on CD-ROM drives of the time; no manual of the XM-5602B found | amber: ESTIMATE |
| `lamp_fd0` | drive front, left: A 01, B 01 | drive in use: ESTIMATE, as on every PC diskette drive | dark green lens SEEN in B 01; lit tone ESTIMATE |
| `lamp_monitor` | right one of the two, a tick joins it to the power button: V 09m05s | power: SEEN lit in V 12m35s, 13m25s; Sony CPD-15SF1/17SF1 manual, page 7 | green, SEEN in the same frames |
| `lamp_saving` | left one, over POWER SAVING: V 09m05s | same manual, page 7: off in normal use, on in suspend and active-off; page 5: flashes when a setting reaches its limit | orange: same manual, page 7; tone ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | first three over the keys, in this order: printed names in K 01, 05 | the printed names | green: ESTIMATE |
| `lamp_program` | fourth, named PROGRAM: K 01, 05 | on or flashing while a key is remapped or a macro recorded: Microsoft KB Q108849 | red: the same article; tone ESTIMATE |

| Part | How it opens | Source | Status |
|---|---|---|---|
| `tray_cd` | door and tray come 122 mm straight out | no photo of an open XM-5602B. Tray with two finger holes and a long opening in the middle: after another maker's drive in `muut/kuvat/o2/popcorn-o2-03.jpg` | ESTIMATE |
| `button_cd` | goes in 1.2 mm, works the tray | place A 01 | travel ESTIMATE |
| `flap_fd0` | its lower edge swings 78 degrees in and up, as a diskette pushes it | shape and shadow line of the flap A 01, B 01 | hinge and angle ESTIMATE |
| `button_fd0` | goes in 2 mm; it belongs to the diskette and works no part | place A 01 | travel ESTIMATE |
| `flap_monitor` | folds forward and down on its lower edge, 115 degrees | V 12m35s, a hand holds it open | direction SEEN, angle about 15 degrees either way |
| Behind that door | eight leaning keys in two halves, latch hole, dot, notch, slot; catches on the door's back | V 12m35s | order, shape SEEN, places SCALED about 2 mm; depth of the panel (6) ESTIMATE; the signs on and under the keys cannot be read and are left out |

## Photo requests

77 answered by the frames of the Vivitron; 78 answered from a sister unit; 79 no longer needed (it was about the CrystalScan display); 80 answered in part by frames of a Mouse 2.0A: underside and oblique view, no square side view.

## Comparison views

| View | Photo |
|---|---|
| `ref_etu` | A 01 |
| `ref_taka` | A 06 |
| `ref_portit` | A 07 |
| `ref_nappaimisto` | K 01 |
| `ref_naytto` | V `monitor/vivitron-1572-edesta-4mWpLEaEvR4-10m45s.jpg` |
| `ref_hiiri` | V `mouse/ms-mouse-2-0a-ylhaalta-sC6w4RWW9UI-00m10s.jpg` (direction only roughly the same) |
| `ref_nayttotaka` | V `monitor/vivitron-1572-takaa-4mWpLEaEvR4-09m22s.jpg` |

## Inside

Code: `gateway_open.py` (parts, steps), `gateway_boards.py`, `gateway_units.py`, `gateway_layout.py` (places on the boards), `gateway_inart.py`,
`gateway_labels.py`. The set-up is that of machine A. SOLVED = read in millimetres through a camera solved from the main board's screws and slots;
two such cameras (B 17, B 21) agree within 3 to 6 mm.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Main board, which one | Intel Advanced/ATX ("Thor"), 430FX: BIOS 1.00.02.CN0T; SB82437FX66, SB82371FB, two 82438FX, PC87306 | A 02, 03, 10, 11; Intel, Advanced/ATX Technical Product Summary (theretroweb.com, page intel-advanced-atx-thor) | SEEN |
| Places on the board | 305 x 244 mm, every connector, chip and empty place | photo of the same board type from straight above (theretroweb.com, thor-top-down), squared up with eight mounting holes, left over 0.5 mm | SCALED |
| What is fitted | no sound chip, sound sockets or game port, no graphics chip, no second level cache on the board; empty COAST socket; four modules | A 10, 11 | SEEN; 32 MB from the start-up picture A 02 |
| Tracks, vias, small parts | in the manner of the board, in the areas where they stand | A 10, 11; the photo from above | drawn, single tracks ESTIMATE |
| Solder side of both boards | pins of the parts in place, tracks invented | no photo of these | ESTIMATE |
| Processor cooler | black heat sink, 50 mm fan KWI | A 11 | SCALED on the socket |
| Processor | plain ceramic case with its pins | hidden under the cooler in every photo; start-up picture A 02 says Pentium 133 | ESTIMATE |
| Graphics card | ATI 109-40100-00, 3D Rage II+ DVD, four memory chips, socketed BIOS, feature connector | A 10, squared up in the card's plane; bracket A 15 | SCALED |
| Power supply | 150 x 136 x 86, PK-6145DT3, label on top, test stickers at the side | A 14; B 21, 24 | SOLVED; numbers on the stickers left out |
| Fan | 92 mm under the supply, five-ring wire guard, turquoise label | A 10, 11; B 17, 21 | SOLVED |
| Disk cage | bent sheet, 157 x 104, holes; empty | A 12; B 17, 21 | SOLVED; depth towards the tray ESTIMATE |
| Bay shelf | plain sheet, 152 x 107 | depth set so that the main board can slide out past it | ESTIMATE |
| Drive bay plate | joggled plate, two windows, slots, hexagon screws | A 13; B 21 | SOLVED; that it comes off before the drives is an ESTIMATE |
| CD-ROM drive body | rear at 202 mm behind the front; name Toshiba XM-5602B | A 03 (name), A 13; B 21 | size SOLVED; sockets at the rear ESTIMATE |
| Diskette drive body | open at the rear, green board | A 13 | layout ESTIMATE |
| Card guide with loudspeaker | cream moulding with pairs of teeth and a round window | A 12; B 17, 18 | SOLVED outline; number of teeth simplified |
| Slot rail, tray | rail with eleven hexagon screws; tray with brass studs | A 10; B 17, 21 | SOLVED; upper end of the tray ESTIMATE |
| Cables | three ribbons, main lead with 20 contacts, drive leads, twisted front leads | A 10 to 13; B 17, 21 | kind and colours SEEN; routes, and which wire sits in which contact, ESTIMATE |
| Order of the steps | cover, cables, card, drives, supply, cage, board | no photo of the work | ESTIMATE |
