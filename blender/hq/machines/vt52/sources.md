# DEC VT52 DECscope: what each detail is modelled from

Code: `model.py`, `case.py`, `keys.py`, `rear.py`, `art.py`. Machine frame in millimetres: x to the
viewer's right, y from the front tip (0) to the rear tip (690), z up from the desk. The references are private: named here
by path, neither in this repo nor on any page.

Short names: **MM** = `open-sources-2026-12-22/ks10/_pdf/vt52-maint.pdf` (maintenance manual; fig. 2-1 also as `mitat-vt52-maint-p015.jpg`,
fig. 3-1 as `nappaimisto-vt52-kaavio-maint-s22.jpg`), **C1** = `open-sources-2026-12-22/ks10/_commons/Terminal-dec-vt52.jpg`,
**C2** = `open-sources-2026-12-22/ks10/_commons/VT52__ADM-3a_and_AT_T_5620_terminals_On_Display.jpg`,
**V** + time = `video-frames/ks10/*/vt52-*-<time>.jpg` (one machine, partly taken apart).

SCALED = cameras were fitted together to eleven frames of V and to C1 and C2. The scale comes from the 19.05 mm key pitch, the
height from the 360 mm of MM. Left over: 3 to 6 px of 2576 in the frames from the front and the rear, 7 px in C2. Widths hold to about 2 mm,
depths and heights to about 5 mm. The drawing in MM is a sketch: it puts the foot of the tower 50 mm higher than every
picture does, so only its overall sizes, the underside and the feet are used.

## Which picture shows which

| Picture | What it is |
|---|---|
| V (all times) | a 240 V machine for Australia; its keys are blue in some frames and look teal in others because of the light |
| C1 | another machine, yellowed, teal keys |
| C2 | a third machine, blue keys, neutral light: the model for the colours |

## Case

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 530 W x 360 H (with feet) x 690 D | MM fig. 2-1 | MEASURED (manual) |
| Side outline | deck slopes 13.3 deg from z 87 to 117; tower front from (127, 117) to (177, 360), leaning 11.5 deg; flat top; back from (609, 360) to (690, 118), 18.5 deg | V 05m40s, 31m40s, 32m10s, 32m05s | SCALED |
| Flanks | planes, 265 half width at the front seam, 238 at the front of the top, 235 at its rear; upper edge radius 20 | V 31m40s, 05m40s; MM top view gives 476 and 448 across the top | SCALED; the rear of the top is 11 mm a side wider than in MM |
| Lower edge of the shell | z 67, rising to the tip at the rear | V 32m05s, 00m35s, C2 | SCALED, about 8 mm |
| Edge radii | 4.5 at front and back, 24 at the front corners | V 31m45s, 24m20s | ESTIMATE from pictures |
| Front slots | 56, two of them half round, pitch 7.96, 4 wide, z 345 to 358; cream wall behind those over the screen, dark behind those over the copier bay | V 31m40s, counted in the pixels | SCALED, counted |
| Hood | 268 x 226 at the front to 250 x 178 at the glass; floor in the plane of the deck, six moulded lines 38.4 apart | V 24m20s, 31m30s | SCALED |
| Holes in the hood's ceiling | 2, 15 and 2 square ones, two thin slots | V 24m20s | counted; depth ESTIMATE |
| Paper panel | 164 x 226, grained, corners radius 9; ledge 169 wide at its foot | V 31m40s, 31m45s | SCALED; section of the ledge ESTIMATE |
| Left lid | x to 54, y 186 to 589, folded over the edge to z 331; 50 curved slots | V 32m05s, 31m40s, C1 | SCALED; number of slots ESTIMATE, 48 to 52 |
| Right lid | y 273 to 589, down the flank to z 216, cut out round the switch panel | V 31m40s, 05m40s, 00m35s | SCALED |
| Wall | 2.5 mm; ribs and screw posts inside left out | - | ESTIMATE |

## Tube

| Item | Modelled | Source | Status |
|---|---|---|---|
| Place of the glass | middle at x -85, 120 mm up the front, 62 mm behind it, leaning like the front | V 24m20s, 31m30s | SCALED |
| Curve | radius 540 | taken over from the 12 in tube of the VT100; the edge of the glass on the floor of the hood agrees within 2 mm | ESTIMATE |
| Picture | 209 x 157, 4:3 for the station's picture; the real 24 x 80 field is lower | neither manual gives its size | ESTIMATE; height deliberate |
| Phosphor | white (P4) | `_pdf/vt52-decscope-users.pdf`, summary of specifications | from the manual |

## Keyboard

| Item | Modelled | Source | Status |
|---|---|---|---|
| Layout and legends | 80 keys and the space bar; barred zero; three blank keys on the pad | V 31m30s, 13m25s; MM fig. 3-1 | read from the pictures |
| Pitch and stagger | 19.05; rows shifted by 0.5, 0.75 and 1.25 of a pitch | V 31m30s, within 1 mm | SCALED |
| Cap shape | top 13.0 x 12.5, 13 high, rows tilted 5 to -8 deg | V 31m30s, 31m45s | ESTIMATE |
| Legend size | letters 5.0, words 2.45, pad figures 5.6 mm | V 31m30s: "Z" 4.7 wide, "CTRL" 2.5 high | SCALED |
| Dark panel | 498 x 108, corner radii 9 and 13, openings follow the key blocks | V 24m20s, 31m30s | SCALED |
| "digital" | seven blocks, 39.6 x 10.7 | V 31m30s; letters from the VT100's drawing | SCALED |
| "decscope" | 56 wide, x-height 7.2, drawn with one pen | V 31m30s | SCALED |

## Right flank, back and base

| Item | Modelled | Source | Status |
|---|---|---|---|
| Switch panel | dark sheet, y 346 to 578, z 113 to 304 in view | V 05m40s, 00m35s | SCALED |
| Switch plate | 65 x 34, OFF and ON, "UNSCREW AND REVERSE FOR 220V", "240 VAC 50/60 Hz 0.5a" | V 05m40s, 23m15s | SCALED. The users' manual lists a US model for 100 to 126 V; what its plate says is not known |
| Breaker button, listing sticker | 17 mm nut; 43 x 14 sticker, its small print guessed | V 05m40s, 32m25s | SCALED; print ESTIMATE. The torn owner's sticker is left out |
| Louvred sheet | 5 columns of 16, pitch 12.55, 57 wide; in the first column three, a slot with the white brightness lever, a taller one, then eleven; round hoods 8.7 high with flat sheet between | V 32m10s, 31m05s | SCALED, counted |
| Hex screws in keyholes | x 42 to each side, z 305 and 173 | V 31m05s, 32m10s | SCALED |
| Type plate | 77 x 17, digital, VT52; the small print is guessed, the serial number left blank | V 32m15s | SCALED |
| Finger holds in the frame and in the base | 9 x 36 and 19 x 50 | V 32m10s, 31m05s | ESTIMATE |
| Base | dark moulding, underside z 17, rising to the front | MM fig. 2-1, V 30m40s, 32m10s | SCALED |
| Rear of the base | runs out from y 654 at the bottom to 684 at the top; upright-edged sheet 425 wide between two cut corners, 476 over all at the bottom | V 32m10s through its fitted camera, corners within 3 mm left and right | SCALED; depth of the cut 13 ESTIMATE |
| Feet | y 250 and 607 | MM fig. 2-1 | SCALED |
| Perforated screen, cover sheet, strain plate, crib card | places and sizes in proportion to the base; the card's text is written anew from what the codes do | V 30m40s, 30m10s, 01m32s; MM | ESTIMATE, about 10 mm |
| Speed switches behind the screen | not modelled | MM ch. 2 | left out |
| Cords | mains with a three-pin 240 V plug, interface cable with a 25-way plug; led to the back, much shorter than the real 2.4 and 7.6 m | V 30m40s, 00m35s; MM | paths and plugs ESTIMATE |

## Colours

| Part | Value | Source |
|---|---|---|
| Shell | #d9d1bd | C2, neutral light; C1 is yellowed, V bluish |
| Dark panel, paper panel | #3a3b42, #33343c | V 31m30s, C2 |
| Keys | black #232429, blue #18528e, red #cb3536 | C2, V 31m45s |
| Base, sheet metal | #443d39, #33343d | V 32m10s, 05m40s |

## Views that repeat a picture

| View | Picture |
|---|---|
| ref_front | `video-frames/ks10/case/` 00m10s |
| ref_shell | `video-frames/ks10/case/` 24m20s |
| ref_top | `video-frames/ks10/case/` 31m40s |
| ref_left | `video-frames/ks10/case/` 31m45s |
| ref_lefttop | `video-frames/ks10/case/` 31m52s |
| ref_right | `video-frames/ks10/case/` 05m40s |
| ref_flank | `video-frames/ks10/case/` 00m35s |
| ref_rear | `video-frames/ks10/case/` 32m05s |
| ref_back | `video-frames/ks10/case/` 32m10s |
| ref_keys | `video-frames/ks10/keyboard/` 31m30s |

## Inside

Code: `open.py` (parts and motions), `inside.py` (housing, bay, base, transformer plate, capacitors), `tube.py`, `boards.py`, `inart.py` (drawn boards), `layout.py` (places).
More short names: **PS** = MP00035 VT52 Field Maintenance Print Set (bitsavers, 43 pages: exploded views p 2-4, board layouts p 8, 12, 18, 23, 38, 42),
**VI** = `video-frames/ks10/internals/`, all of one 240 V machine: 01m25s rear, 02m05s boards from below, 04m50s tube in place from below, 06m55s tube out, 10m25s empty shell, 11m15s lid, 23m50s transformer.
Order of removal: MM 5.3, with the terminal turned over for everything but the lids. MM 5.3.6 takes the transformer plate out after the copier cover, the base and the logic boards: unplug it from the supply board, undo two 8-32 nuts and slide it out. It comes last here, so that the monitor board, the keyboard and the tube go first.

The places of the opened parts are free, not from a source: they are chosen so that everything stays on the table of a museum niche. They also stay between the neighbours on the narrower table at ITS (x -685 to 595 mm). The base stands upright at the back with the bottom sheets in front of it, the copier cover hangs above the top cover and the monitor board above the back plate.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Tube socket leads | run straight back to the monitor board | none | place on the board ESTIMATE |
| Fan | none; cooled through the louvres and the punched sheet | PS, VI (no such part) | does not exist |
| Microprocessor | none; a microprogram in ROM runs on ordinary logic chips | MM, PS p 18 | does not exist |
| ROM, UART and timing board 54-11743 | chips, two rotary switches, two slide switches, plugs | PS p 18; VI 02m05s | SCALED from the drawing |
| Data path and memory board 54-11745 | chips, fourteen grey 2102 memories in two rows | VI 02m05s; no layout drawing found | SCALED from the photo, about 3 mm |
| Four empty ROM places on the timing board | bare holes | VI 02m05s | the places are in the drawing PS p 18 |
| Free edge connector of the data board | white, 77 x 9 beside the one that joins the boards | VI 02m05s | SCALED |
| Wire bridges, disc capacitors on both | groups of bare wire between the chips, about as dense as in the photo | VI 02m05s | places ESTIMATE |
| Character generator 54-11815, interface card | 152 x 51 each, plugged on the boards solder side up | PS p 38, 42; VI 02m05s | size from PS; tracks ESTIMATE |
| Height of the logic boards | z 62 | VI 02m05s | ESTIMATE |
| Monitor and supply board 54-10886 | all large parts, brightness lever, high voltage shell, loose wires | PS p 8, 12; VI 01m25s | SCALED; upright at y 592, part heights ESTIMATE |
| Heat sink | channel 340 mm long in all, two TO-3 and two flat transistors, white paste | PS p 2; VI 01m25s | SCALED; centred so that its holes meet the outside screws (PS has it about 5 mm off); the T-shaped tongue on top and its bend ESTIMATE |
| Keyboard board 54-11170 | 457 x 203, chips in the rear strip, connector lead | PS p 23; `keyboard/` 13m25s | SCALED; rear margin 5 mm short to clear the glass |
| Black key frame | open at the front in the original, a closed plate here | `keyboard/` 13m25s | simplified, the closed model's own part |
| Picture tube | 280 x 214 over the glass, black coating with bare silver band, notice, maker's label, green tape, steel band | VI 04m50s, 06m55s; PS p 22 | SCALED; bulb profile and neck length (end near y 480) ESTIMATE; label print grey dummy lines |
| Tube carrier | two zinc-coated plates, strap, rods to the upper ears, wire loop, earth lead | VI 04m50s, 06m55s; PS p 3 | SCALED, about 5 mm; way of the rods ESTIMATE |
| Yoke, neck socket, high voltage lead | copper winding between white rings, magnets, plug; cup on the right flank of the bulb | VI 04m50s | SCALED; place of the cup, hidden in the photo, ESTIMATE |
| Tube shroud, deck z 203, bay floor z 109, posts, ribs, rear wall | light grey moulding, one with the housing | VI 04m50s, 10m25s, 11m15s | shapes SCALED, heights ESTIMATE |
| Copier bay | empty room at the right, floor with round hole and slots | VI 04m50s, 10m25s; MM ch. 1 | SCALED, about 8 mm |
| Lattice under the lids | rectangular ribs | VI 11m15s | count ESTIMATE |
| Openings of the base | front, rear with side bays, one for the mains lead | VI 02m05s; PS p 4 | outline ESTIMATE, about 8 mm |
| Transformer plate | L-shaped steel, transformer turned 32 degrees, CORCOM filter, breaker, switch, leads with violet nuts | VI 23m50s; PS p 28, 30 | SCALED; place in the bay and way of the leads ESTIMATE |
| Smoothing capacitors | white and blue under a clamp; they stay in the housing | VI 04m50s | SCALED; height z 133 ESTIMATE |
| Supply ribbons, header of the keyboard plug | two ribbons of nine wires; the header nearest the lead in the photo | VI 02m05s, 04m50s | ESTIMATE |
| Transformer leads | violet and teal secondaries in one tied bundle to a plug by the supply board; violet nuts join thin black and white mains wires | MM 5.3.3 item 5; VI 04m50s, 23m50s | bundle and plug from the photos; hole in the bay wall and exact way ESTIMATE |
| Yoke plug | six-way, joined to the monitor board | MM 5.3.3 item 7, fig. 5-18; VI 04m50s | SCALED; order of the colours ESTIMATE |
| Terminal block on the monitor board | black, two screws, red leads | VI 01m25s | SCALED |
| Words under the keyboard | "VT51/VT50H KEYBOARD", "5411170" | VI | read |
| Slots of the back plate | cut behind the hoods in the openable model only | PS p 2; VI 01m25s | the closed model has a blank sheet there |
| Print on chips | grey dummy lines | unreadable in every source | left out |
| Mains cord | lies aside with the data cord; it is really fixed to the transformer plate | VI 23m50s | simplified |
| Dark strips under the joints of the lids, behind the back plate and at the lip of the base | one-sided faces that stand in for the closed model's black filling; they leave with their part | none | not in the real machine |
