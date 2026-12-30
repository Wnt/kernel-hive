# IBM 3278 Model 2 (terminal of the IBM 3033 station): what each detail is modelled from

Code: `model.py`, `case.py`, `ports.py`, `keys.py`, `art.py`. Terminal frame in
millimetres: x to the viewer's right, y from the front face (0) to the rear (533), z up from the desk.
Only the terminal is modelled, not the cabinets of the mainframe. Private photos are references only: named here
by path, neither in this repo nor on any page.

Status: MEASURED = printed in a manual or read from a tape measure in a photo; SCALED = from photos through a
fitted camera or a known size; ESTIMATE = no source shows it.

## Sources

| Short | Path | Shows |
|---|---|---|
| OEC | `ref/muut-lahteet-2026-12-22/ibm3033/naytto-oec-edesta.jpg` | front, from slightly below; black and white |
| AJK | same folder, `naytto-ajk-edesta.jpg` | front and top, from the left |
| STU | same folder, `naytto-stuttgart.jpg` | front and left flank. Its keyboard is an operator's version: not used |
| BNC | same folder, `liittimet-takaa-rescue1130-1928.jpg` | connector field, covers off |
| INS | same folder, `sisus-rescue1130-1925.jpg` to `-1929.jpg` | the machine without covers |
| CL | `ref/open-sources-2026-12-22/ibm3033/_commons/IBM_3278_terminal.jpg` | left flank and front |
| CR | same folder, `IBM_3278_and_3279_terminals.jpg` | front and right flank (the 3279 beside it not used) |
| V15, V17, V30, V32 | `ref/video-frames/ibm3033/`, frames `wSdBwqOXRL0` at 0:15, 0:17, 0:30, 0:32 | top grille and rear |
| V95, V100 | same video at 1:35 and 1:40 | front with the front cover off: connector field, shield, controls |
| CHM | `pilvi-refs/ibm3033/front-01-chm-102741497.jpg` | front of a 3278-2; with V100 rectified on the fitted controls, good to about 1.5 mm |
| K75 | `ref/ebay-2026-12-22/ibm-3278/287582505049` | 75-key keyboard, Canadian French, with tape measure |
| K87 | same folder, `137867905676` | 87-key US keyboard: legends, colours. Its black hole plate is an added cover, left out |
| KG | same folder, `315671876349` | gold-plated keyboard: underside only, never colour |
| P-... | `pilvi-refs/ibm3033/` | 75-key US keyboard (`keyboard-04`, `-05`, `-07`, `-11` to `-13`; `-03` straight from above), flanks (`left-03`, `right-01`), brochure (`front-04`) |

Manuals: **PP** = GA27-2851-0 and GA27-2787-4 Physical Planning; **MI** = SY27-2510-7 Maintenance Information;
**PC** = S126-0020-4 Parts Catalog; **OG** = GA27-2890-4 Operator's Guide.

OEC, AJK and STU were fitted together: most points within 2 px, three between 3.5 and 5.6 px. CL and CR were fitted to
the finished front as a check: on CL most points within 10 px, two at 21 and 32; on CR all within 13 px. The upper rear corner on CL falls about
28 mm beyond the 533 mm of PP, at the edge of a wide-angle picture; PP was kept.

## View and photo

| View | Photo |
|---|---|
| `ref_oec` | OEC |
| `ref_ajk` | AJK |
| `ref_stuttgart` | STU |
| `ref_liittimet` (covers off) | V95, similar angle, camera not fitted |

## Terminal

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 406 W x 483 H x 533 D, rear top edge at 406, lower part 317.5 deep, feet 12.7 | PP | MEASURED (manual) |
| Side outline | top falls from 478 to 409, rear leans in to y 466 at the foot, underside rises from the stand at y 148 to z 172 | OEC, AJK, STU fit; CL, P-left-03 agree | SCALED |
| Crown of the top | 6.5 across | OEC, AJK at the front; same value kept to the rear | SCALED, rear ESTIMATE |
| Seams of the side covers | x +-170; down the front of the stand at +-176 | AJK, CL, CR, V17, V32 | SCALED |
| Rounded edge flank to underside, stand corners | radius 16 at the front to 8 | CL, CR | SCALED by eye |
| Bow of the flanks | 8.6 at the front, easing to 0.7 | front from the three-photo fit; how it eases ESTIMATE | mixed |
| White rim, black panel | panel 386 x 301 with bowed sides | OEC, AJK, STU | SCALED |
| Grille in the top | rear half, 54 slots front to rear, pitch 5.96, over a lattice of cross bars | V15, V17, V30, V32; front edge PC fig. 1 | slots counted across two frames, 54 +-3; pitch of the lattice ESTIMATE |
| Grille under the screen | 57 slots 3.4 wide, pitch 5.96, y 68 to 114 | first slots and pitch OEC; full width from the dark band in OEC and CL | pitch SCALED, count ESTIMATE |
| Latch of the front cover | tab 20 wide, middle of the underside | STU, CR; MI 6.1 | SCALED |
| Ring and plug on the right flank | 25 across, grey middle 17, y 146 z 227; place of the optional Security Keylock | CR, P-right-01; PC fig. 1 items 6 and 5A | SCALED |
| Rear wall | plain, no screws or vents seen | V17, V30, V32 | seen |
| Lower rear plate | seam at z 111 | V17, V30, V32, perspective allowed for | SCALED, about +-8 |
| Nameplate | silver, IBM and 3278, 56 x 14, at the viewer's left, z 353 | V17, V30; PC fig. 1 item 28 | position and width SCALED, height and lettering by eye. A mark after 3278 is unreadable and left out |
| Opening for the 3270 PC cables | left out: belongs to that attachment | MI fig. 5-4 | left out |
| Carrier of the display | two cast brackets, a pan and two uprights, seen only with the covers off | INS shows cast brackets on a pressed pan | simplified, sizes ESTIMATE |
| Feet | four, black, 26 square | PP; V95 | height MEASURED, width SCALED |
| Wall thickness, base sheet | 3 mm shells, plain sheet | INS shows a pressed frame, not modelled | ESTIMATE |
| Opening in the base | 2 x 3 in, 2 in from the side, 6 in from the front | PP | MEASURED (manual) |

## Screen

| Item | Modelled | Source | Status |
|---|---|---|---|
| Glass, visible outline | 270 x 208 at the corners, bowed to about 282 x 218, corners 13 | V100, CHM rectified; OEC, AJK, STU | SCALED, corner radius +-3 |
| Opening in the panel | 294 x 230 at the corners, sides bowed out 4.8 to 304 at mid height, corners 13 | V100, CHM rectified; OEC shows the same bow | SCALED, corner radius +-3 |
| Curvature | sphere, radius 620, foremost point y 1.5 | same fit: 600 to 650 fits equally well | SCALED |
| Lit area | 268 x 201, drawn on the glass; the real raster is 266.7 x 203.2 | MI 5.1.3, 5.2 | MEASURED (manual), 2 mm lower for the station's 4:3 picture |
| Picture | text area of the station's own screen picture (`screen.webp`, cut out by `ibm3033_art.crop_screen`), without window frame and scroll bar; about 94 % of the glass width. Stretched upwards by a fifth: 80 columns by 24 rows and status line on the 4:3 raster of MI | station picture; OEC and the 3278 video at 0:45 for how full the screen is | deliberate; the real tube is green only |

## Controls and marks on the front

| Item | Modelled | Source | Status |
|---|---|---|---|
| Badge IBM | eight-bar letters 20.2 wide on a 25.5 x 15 plate, middle of the top | letters V100 20.5, CHM 20.2; plate V100, CHM | SCALED |
| Lights 1 and 2 | red, in a dark window, left | AJK, STU (lit); digits CL, V100 | SCALED |
| Mains switch, lamp over it | red rocker with I and O, red lamp 5.4 across, in a recess 19 x 64.5 | V100 64, CHM 66 high; CL, STU | SCALED |
| Model plate | 26 x 21.5: four blank windows, "3278 2" as on CL (V100 and CHM read "3278-2": slip-in characters), field of the serial number blank | size V100, CHM; text CL | SCALED |
| Dual-case and Normal/Test switches | blue; "A,a / A" and "Normal / Test", flush with the left edge of the switches | V100, CHM, OEC; names OG ch. 2 | SCALED |
| Blank window above them | 17.7 x 26.7 | OEC, STU, V100 | SCALED |
| Contrast and brightness knobs | half-filled circle, sun | CR, V100, P-front-04; OG ch. 2 | SCALED; collar with small lever ESTIMATE |
| Symbol of the audible alarm above the contrast knob | left out: optional feature | P-front-04; OG ch. 2 | left out |
| "01F", bar codes, stickers, paint chips | left out: marks of those units | STU, CL, AJK | left out |

## Connectors

They are at the FRONT of the lower frame, on the viewer's left, behind the front cover (V95; MI figs. 4-3, 4-4;
PC fig. 2), although the file name of BNC says rear. Cables leave through the base. Positions were scaled from V95, taken
as square-on, by the width of the stand; good to about 5 mm. Depths are ESTIMATE.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Deck | faces down and forward, tipped 53 degrees | V95, BNC | angle SCALED, roughly |
| I/O | BNC socket on a black plate, brown disc capacitor | BNC, V95 | SCALED |
| PRTR, RDR | two blanking plates with a tongue | BNC, V95 | SCALED |
| KEYBD | female 25-way D connector | BNC, V95; plug K75, P-keyboard-05 | SCALED |
| J1 | mains inlet with three pins, on a grey plate | BNC, V95 | SCALED |
| F1 | fuse holder, "2A SB" | BNC, V95 | SCALED |
| Stamped words I/O PRTR RDR KEYBD C J1 B F1 | as listed | BNC, V95 | SCALED |
| Wing nut, cable retainer, clip plate, frame tube | simplified | BNC, V95 | SCALED; terminal block and some screws left out |
| Low-voltage shield | one moulding 239 wide, two rows of 26 slots, a ledge between the upright and the sloping half | V95 | SCALED, slots counted |
| Rating label | Type/Mod. 3278, kVA .16, V 120, A 1.3, Hz 60, 1 phase, IBM | BNC, V95 | SCALED, text read; no serial number |
| Approval label | IBM, CSA, three lines | V95 | SCALED, text read; the mark simplified |
| Rainbow sheen of the plating | plain gold-coloured metal | BNC, V95 | simplified |
| Coaxial cable, mains cord | left out | | left out |

## Keyboard

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 432 W x 248 D | K75 (tape measure); PP 17 x 10 in | MEASURED |
| Side outline, scoop at the rear | front edge 24, deck rising 0.2 per mm, scoop, rear ledge | K75 01, 17, 18, 19, one joint fit; P-keyboard-06 agrees | SCALED |
| 75 keys, positions | main block 14.75 pitches of 19.05, two side blocks of eight | K75; P-keyboard-04 | SCALED |
| Legends | US typewriter layout; a plain bar over 1; height and stroke in key pitches: letters 0.32 and 0.057, digits 0.24 and 0.05 | P-keyboard-03, -11, -12, -13; OG fig. 3-2; K87 for the dark keys | text seen, drawn stroke by stroke |
| Stepped RESET and ENTER | low blank half towards the space bar | K75, K87, P-keyboard-11 | SCALED |
| Tops of the caps | 0.62 of the pitch wide, 0.72 deep | P-keyboard-03 (0.61 and 0.73), -11, -12 | SCALED |
| Dividers | two upright fins with draft, 6.4 thick on the deck and 3.4 along the top, close beside the hole of the main block | P-keyboard-03 (6.5 at the foot), -12, -13; K75, CL | SCALED, thickness along the top by eye |
| Flap with black latch | opens forward over the Problem Determination Guide | K75, CL; OG fig. 3-1 | SCALED; angle 75 in the opened version ESTIMATE |
| Underside | casting, four round feet, tilt plate with a hole, cord channel, hinge rod | P-keyboard-07 (scaled from the four corners of the case), K75, KG | SCALED; ribs and lettering of the casting left out |
| Cord and plug | black, pale braid and ferrule at the plug, 25-way D | K75, P-keyboard-05 | SCALED; route on the desk free |

## Colours

| Item | Modelled | Source | Status |
|---|---|---|---|
| Covers, keyboard | pale pearl grey-cream, lighter than the yellowed photos | AJK, CR, K87 | by eye |
| Panel | near black, fine texture | AJK, CL, V95 | by eye |
| Keys | white and charcoal | K87, K75, P-keyboard-11 | by eye |
| Switches | red and strong blue | AJK, CL, V100, CHM, P-front-04 | by eye |

## Lamps and parts that open

| Lamp | Where | Meaning | Source |
|---|---|---|---|
| `lamp_power` | light 3, over the mains switch; red | comes on with the switch | OG fig. 2-2 and its text; MI fig. 4-1 |
| `lamp_sweep_power` | light 1, left in the window above; red | "Sweep Indicator"; comes on with the switch | OG; MI, terminal failure MAP, step 065 |
| `lamp_tube_power` | light 2, right in the window; red | "High Voltage Indicator"; comes on when the tube has warmed up | OG; MI, step 067 |

They are dark in the model; red when lit as in AJK and STU.

| Part | Opens | Room | Source |
|---|---|---|---|
| `flap_guide` | the flap at the front of the keyboard turns 160 degrees forward and lies in front of it, inner side up | 6 cm in front of the keyboard | P-keyboard-14, -15; angle by eye; it rides 5 mm up on the way, for the place of the hinge is an ESTIMATE |

Under it lies the Problem Determination Guide with its wire binding along the front edge (P-keyboard-15: words and arrangement; its form number left out).

## Inside

Code: `open.py` (parts and motions), `inside.py` (frames, casting), `tube.py` (tube, yoke, high-voltage unit), `gate.py` (card cage), `power.py` (lower frame), `inside_art.py` (drawn boards, labels, plating), `layout.py` (places).
More short names: **R25-R29** = `muut/kuvat/ibm3033/` `sisus-rescue1130-1925` (right), `-1926` (rear), `-1927`, `-1928`, `-1929` (from above); **V65, V70, V75, V80, V85, V90** = `video-frames/ibm3033/internals`, seconds of the film;
**MI** = Maintenance Information SY27-2510-7 (figs. 4-4, 4-5, 4-11, chapter 6), **PC** = Parts Catalog S126-0020-4 (figs. 1, 2, 5, 6).
Places: one joint camera fit of R25, R26, R29, V65 and V80, scaled by the closed model's casting; most points agree within about 4 mm.
Order of removal: MI ch. 6; that the gate swings on its rod and is not lifted off: MI ch. 6, PC fig. 2.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Lower frame | tray with two bent rails, corner posts, rear wall with two pressed windows, two punched fields in the floor | R25, V65, V75, V80; PC fig. 2 item 25 | SCALED; hidden parts of the floor ESTIMATE |
| Upper frame | pressed pan, raised edges, three openings, sloping front; bent rods and keyhole plates at the rear | R25-R29, V65, V70; MI fig. 4-4 | SCALED |
| Display casting | ring with two arms, four studs, two makers' plates, notices, yellow hazard strip | R25, R29, V65, V80 | SCALED; small print grey bars |
| Picture tube | black coated bulb, neck, four braids and a spring, reddish anode patch, notices | R25, R29, V65, V80, V85 | SCALED; sections of the bulb between the photos ESTIMATE; tube number left out |
| Face and picture of the tube | the closed model's own | as outside | as outside |
| Yoke, cone shield, socket | tan sleeve, bright cone, white socket with red, yellow and blue leads | R25, R26, V65, V70 | SCALED; the coils inside the sleeve plain |
| High-voltage unit and its support | pin casting, control board with 3 chips, 21 axial parts and 4 cans, gold box | V65, V70, square-on part of V70 | SCALED; values of parts not read |
| Gate | zinc frame leaning 12 degrees, white card guides, vented box of the audible alarm at the top rear, black pin field | R26-R29, V80, V85, V90; MI fig. 4-4 | SCALED; swing of 80 degrees ESTIMATE |
| Cards F, G and D (analog), yellow top connector F3/G3 | three of eight places filled | V85, V90 | SCALED; the faces turned to each other ESTIMATE |
| Yellow flat cable, black loom | along the pan and round the rear to the gate | V65, V70, R26, R29 | SCALED; number of wires ESTIMATE; the flat cable ends 45 mm short of its fold behind the rods |
| Cables on the rear of the gate | coil of black cable, five earth leads on one screw, loop of thin coloured leads, yellow fan to a white plug | R26, V70 | SCALED by eye; ends and order ESTIMATE |
| Low-voltage shield | the closed model's own, opened at the rear | as outside; PC fig. 2 item 1 | as outside |
| Low-voltage supply | board with plugs J1 to J4, five fuses, capacitors, heat sink | MI fig. 4-11 (arrangement, lettering); V80, R25 (blue capacitors from the side) | arrangement from the drawing; sizes, depth and colour ESTIMATE |
| Transformer | black box 160 x 118 x 85 with "788977A" | V65, V75, V80 | SCALED |
| Resonance capacitor, spring clip | can with rubber cap, coiled spring round it | V65, V75 | SCALED |
| Prime power box, label, plug P3 | grey box with the yellow line-voltage notice, brown plug | V65, V75 | SCALED; text read |
| Spare cable | tied coil in front of the capacitor | V65, V75 | SCALED |
| Selector pen, magnetic slot reader, key lock parts inside | options | MI fig. 4-4, PC fig. 2 | left out |

### Keyboard (`keyboard.py`, parts in `keyboard_inside.py`)

**K1, K2, K3** = `pilvi-refs-v2/ibm3033/` `inside-keyboard-01` (87-key, bare switches), `-02` (plate from below), `-03` (logic card off); **K87b** = K87 with its cover off; **K75b** = K75 with its cover off (green card, rubber sheet); **VK** = `ref/uudet/ibm3033/video/internals`, keyboard without cover, inside of the cover.
The key assembly was photographed bare only as the 87-key version. K75b shows the same card, connectors, rails and casting on the 75-key one: the 87-key photos are used for these as a **sister model**.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Order | four corner screws from below, cover, two end screws, key assembly, card, clicker | PC fig. 6; K1, K3 | from the drawing |
| Top plate | gold-chromated, front and rear edges folded down to a rail; two black guides for the space bar | K1, K3, VK (sister model); K75b | SCALED by the key pitch; depth of the sandwich ESTIMATE |
| Switches | 76: black ring, bright cup, white centre, upright tongue; one under each key, two under the space bar | K1 (sister model) | SCALED; under the wide keys at the middle, ESTIMATE |
| Bottom plate | bends down at the rear to a level strip under the card, notch for the clicker | K1, K2, K87b | SCALED; its pressed ribs, seen only from below, left out |
| Logic card | 263 x 43, two screws, 40-pin ceramic chip, three small chips, three metal modules, 30-way edge connector | K1, K75b, K87b | SCALED by the 40-pin chip; tracks free |
| Cable plug | 24-way black connector on its own small board, fan of coloured wires under a clamp with two screws | K1, K75b | SCALED; order of the wires as seen in K1 |
| Printed strip | tracks beside the card | K87b | SCALED |
| Clicker | blue coil 28 long between two steel plates, black and white twisted lead along the rear rail | K1, K3, K87b, VK | SCALED; place of the coil taken from the rear right corner |
| Casting | walls, round bosses, corner pads with holes, notch at the front | K1, K75b, K87b, VK | SCALED; height of the walls ESTIMATE |
| Inside of the cover | four corner posts | VK, PC fig. 6 | SCALED; ribs of the wall left out |
| Grey rubber sheet over the plate | left out: torn to shreds in K75b, gone in K1 and VK | K75b | left out |
| Numbers on the cream labels | card connector as read; the others grey bars | K75b, K1 | simplified |

## Photo requests

298: the low-voltage supply out of its frame, from the front and from above (known only from the drawing in MI fig. 4-11).

117 (rear), 118 (flanks), 119 (front panel) and 166 (top) are answered well enough to model from by the video frames and
photos above. A sharp square-on photo of the rear nameplate and of the top grille would still improve them.
