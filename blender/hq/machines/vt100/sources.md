# DEC VT100: what each detail is modelled from

Code: `model.py`, `case.py`, `rear.py`, `keys.py`, `art.py`. Machine frame in
millimetres: x to the viewer's right, y from the front lip (0) to the rear (360), z up from the desk.
Seller photos are private references: named here by path, neither in this repo nor on any page.

Short names: **A** = `ebay-2026-12-22/dec-vt100/158254867793/`, **B** = `ebay-2026-12-22/dec-vt100/257413448150/`,
**C** = `ebay-2026-12-22/dec-vt100/920027328610/`, **D** = `ebay-2026-12-22/vt100-osat/960173806691/` (unused VT100 keyboard, boxed since 1984), **E** = `ebay-2026-12-22/vt100-osat/267818341356/` (VT100 keyboard), **F** = `ebay-2026-12-22/vt100-osat/225789197935/` (VT100 basic video board with its port bracket),
**N** = `muut-lahteet-2026-12-22/vt100/` (private; a VT100 made in 1983, square from front, side and rear: `kotelo-*-01.jpg`; its jackscrews measure 46.7 mm against 47.04),
**V** = `video-frames/vt100/` (private video frames, two VT100s; the coloured caps of the word-processing keyboard not followed),
**L** = `posters/decos/gallery/04-dec-vt100-terminal.webp`
(Jason Scott, CC BY 2.0), **H** = `hw-refs/classic-desks/vt100/`,
**UG** = VT100 User Guide EK-VT100-UG (vt100.net/docs/vt100-ug), **TM** = VT100 Technical Manual ch. 1 (vt100.net/docs/vt100-tm),
**MM** = VT100 Mini Maintenance Hardware Guide EK-VT100-J1-001 (deramp.com).

SCALED = a camera was fitted to the photo from the manual's outer sizes; the 25-way connector's jackscrews then
measure 48.8 mm against the true 47.04, so scaled sizes hold to about 3 %.

## Which terminal is in which photo

| Photo | Type plate or badge | Verdict |
|---|---|---|
| A (17 pictures) | plate MODEL VT100-AA, 115 VOLT, 50/60 HZ, 3.0 AMP; badge VT100 | true VT100: the model for the terminal |
| B (5 pictures) | none visible | VT100 keyboard alone; SET-UP, 3, 6 and D caps missing on it, drawn from UG fig. 1-2 and H |
| C (4 pictures) | plate MODEL VT 101 | VT101. Differs: port slot on the other side of the door, two door screws, COMM, VIDEO OUT and KEYBOARD only, indicator OFF LINE in place of LOCAL, other fuse and voltage panel. Used only for how the keyboard plug sits in its jack |
| D, E | label LK07 keyboard board, SET-UP crib underneath | VT100 keyboard: the model for the keyboard |
| F | board marked VT100 BASIC VIDEO | true VT100 port bracket |
| L, H front, H museum, H threequarter | badge VT100 | true VT100 |

## Terminal

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 457.2 W x 368 H (with 12 mm feet) x 360 D | TM ch. 1 (45.72 x 36.83 x 36.20 cm), UG fig. 2-1; depth by camera fit 357-362 | MEASURED (manual) |
| Side outline: front leans 8.8 deg, rear wall 1.4 deg forward above the seam and 3.6 deg under below it, top slopes 7.6 deg, corner radii 28 and 26, undercut 49 mm deep | as listed | N side, N rear, A 05, 07: one body fitted to the traced edges of all four photos with a free camera each, 1.6-4.4 px left | SCALED |
| Seam between cover halves | z 116.5 (104.5 above the underside), 1.5 mm groove | N side, N rear, A 05, 07 (same fit; each group alone gives 103.4-105.1) | SCALED |
| Black front moulding, over the top | x -199..89, from z 141 up the front to y 232 on the top, corner radii 28 and 22 | A 01, 05, 06; L | SCALED |
| Screen opening and funnel | 267 x 177 at the front to 247 x 153 at the mask, 50 mm back | A 01, 02; L | SCALED |
| Picture area | 204 x 153, drawn on the curved glass: 4:3 for the station's picture, as wide as the real 203 x 127 character field; it fills the height of the opening | TM ch. 1; L (lit) | width MEASURED (manual), height ESTIMATE (deliberate) |
| Curve of the tube | radius 540 | A 09: circle fitted to the bare tube seen in profile, rms 0.3 px; scale from the tube's height, about 222 mm, in V internals | SCALED, 520-560 |
| Badge "digital VT100" | 76 x 17 plate, centre x 158.7 z 170; seven white blocks, red VT100 | A 01; N front; L; H museum; letters of the word mark traced from `open-sources-2026-12-22/pdp1170/muu-kilpi-masthead.jpg` | SCALED |
| Knobs on the front | none: brightness is set with the arrow keys in SET-UP | UG ch. 1 | MEASURED (manual) |
| Rim round the moulding | pale bead 2.7 wide, about 1.3 proud | V vents (cover from above) | SCALED |
| Top slots, right of the moulding | 46 slots, pitch 6.0, 89 long, 3 wide | A 05, 06 | SCALED, counted |
| Rear slots | 49 slots, pitch 5.66, round lower ends at z 261, running over the top corner | N rear (counted in the pixels); A 03, 04 | SCALED, counted |
| Access door | 106 x 267, flush, in an opening 113 x 272 across both covers; pale recess for the fingers under it | N rear; A 10; MM 5.2 | SCALED |
| Door screws | 4 slotted captive screws in dimples | A 10; UG fig. 2-2; MM 5.2 | SCALED |
| Port slot in the door | stepped: 21.5 wide z 111-169, 15 wide down to z 55, round end | N rear | SCALED |
| COMM. | 25-way D, male, upright, 13-pin row toward the outer side, two hex posts 47.04 apart, black moulded shell | A 03, 10, 12; F 02; UG fig. 2-2 (EIA) | SCALED + connector standard |
| VIDEO IN, VIDEO OUT | two BNC sockets with round flanges, IN above OUT, z 101 and 81 | N rear; F 02; UG fig. 2-2 (J8, J9) | SCALED + BNC standard |
| KEYBOARD | plain 7.4 mm hole in the black bracket, 1/4 in three-contact jack behind it, z 63 | N rear; F 02; UG fig. 2-2 | SCALED |
| 20 ma. OPTION | raised words, so spelled, and a small arrow only: no option fitted, no connector | N rear; A 10; UG fig. 2-2 | SCALED |
| Raised words COMM., VIDEO IN, VIDEO OUT, KEYBOARD | 3 mm capitals | A 10, 12 | SCALED |
| Fuse holder | knurled black cap 19 dia at x -125.3 on the seam, "3A 250V", FUSE round it | N rear; A 11; UG fig. 2-2 | SCALED |
| Power switch | black bat handle in an upright slot 6.8 x 11.8, nickel nut behind, 1 above and 0 below on black discs, x -170 | N rear; A 11 | SCALED |
| Warning words | two raised lines about the fuse, in a 98 x 29 recess | N rear; A 11 | SCALED |
| Type plate | 88 x 14 silver label: digital, MODEL VT100-AA, 115 VOLT 3.0 AMP, 50/60 HZ PH WIRE; serial number left blank | A 11 | SCALED |
| Inlet panel | window 87 x 33: caution sticker with STOP triangle, two Phillips screws, slide switch reading 115, C14 inlet with three blades and two rivets 40 mm apart. The 1983 unit in N has another supply (red voltage selector, one bolt); the older one is modelled, to match the plate | A 11, size N rear; inlet from IEC 60320 | SCALED + standard |
| Mains cord | not modelled, as on the other machines; the inlet is open | UG (detachable cord) | left out |
| UL and CSA stickers | lower rear | A 03, 10 | SCALED |
| Inspection stamps | left out: they belong to that one unit | A 10 | left out |
| Two finger notches at the rear edge | 16 wide and 22 high, narrower at the top, at x 51 and -66, a pale pop fastener showing in each | N rear; V ports; MM 5.10 | SCALED |
| Rubber feet | five, 22 square in raised frames | A 03 (underside) | SCALED |
| Plungers underneath | four slotted | A 03 (underside); MM 5.13 | SCALED |
| Front pop fasteners | two pale buttons, x -178 and 67, standing 3 mm out under the lip | A 03 (underside); MM 5.10 | SCALED |
| Perforated grilles underneath | brass-coloured 269 x 97; fine mesh 116 x 245 | A 03 (underside) | SCALED: brass about 31 columns of 11, every other column half a hole lower; mesh count approximate |
| Wall thickness, inside of the covers | 2.5 mm shells | A 07-10 show thin moulded shells | ESTIMATE |

## Keyboard

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 457.2 W x 203.2 D x 88.9 H | TM ch. 1; UG fig. 2-1 | MEASURED (manual) |
| Side outline | round nose, top rising 12.9 deg to 88 at the rear, rear corner radius 20 | D 09, 13 (square from the side); UG fig. 2-1 | SCALED |
| Parting line | z 31, 1.4 mm groove all round | D 08, 09, 10, 13 | SCALED |
| Black panel | 440 x 152, corners 13, flush, from y 21 to 170 | D 04, 09, 13 | SCALED |
| 83 keys, positions | rows staggered 1.5, 1.75 and 2.25 pitches from ESC; pad 17 pitches from ESC | D 04; B 02, 03, 04 (camera fit to the 19.05 mm pitch, worst error 4 px); UG fig. 1-2 (count, legends) | SCALED |
| Key height and slope row by row | 11.5 mm over the panel at the rear, about 8 in front; tops tilt 0 to -10 deg against the panel | D 09, 13 | SCALED |
| L-shaped RETURN; stepped SHIFT and CAPS LOCK | own shapes | D 04-07 | SCALED |
| Legends | light engraved sans, drawn stroke by stroke | D 04-07; UG fig. 1-2 | SCALED |
| Indicator strip | 172 x 18: ON LINE, LOCAL, KBD LOCKED, L1-L4 over seven lamps; SET-UP functions over 2-0 | D 04; L; UG fig. 1-2 | SCALED |
| Lamps `lamp_online`, `lamp_local`, `lamp_locked`, `lamp_l1` to `lamp_l4` | from the left, one under each name: round red LEDs of 3 mm behind the smoky strip, all but black when off. ON LINE and LOCAL: which of the two states the terminal is in, one of them always lit; KBD LOCKED: the keyboard is off; L1 to L4: set by the host with ESC [ 1 q to ESC [ 4 q, cleared with ESC [ 0 q | order D 04, B 02; look of the dark lamps N `nappaimisto-tekstit-01`; meaning UG ch. 1 and 3 (DECLL) | place and order SCALED, size and the lit red ESTIMATE (red LEDs on the board: N-keys) |
| Cord exit | right flank at the parting line, 18 mm from the rear | D 09, 11, 16; E 05 | SCALED |
| Coiled cord and plug | black, 1/4 in three-contact right-angle plug seated in KEYBOARD: round barrel, square arm cut off flat | D 04, 16; V cables; E 05; C 03; UG ch. 1 (1.9 m stretched) | SCALED, route on the desk free |
| Underside | four rubber feet, square turning round, in raised frames; two finger wells; speaker slots 9 + 3; two screw wells | D 16, 17, 18; E 05, 06 | SCALED |
| SET-UP crib | 214 x 107 label, pencil boxes empty | D 16; E 06 | SCALED, small print shortened |
| Part-number slip and bar code underneath | left out: filled in by hand for that one unit | D 18; E 05 | left out |

## Colours

| Item | Modelled | Source | Status |
|---|---|---|---|
| Covers | pale cream-grey, a touch warmer than unused plastic | D 09, 11 (unused); A 10, 11; H museum | SCALED |
| Front moulding, keyboard panel | brown-black (terminal) and charcoal (keyboard), textured | A 01, 05; D 04 | SCALED |
| Keys | glossy black | D 04-07 | SCALED |
| Indicator strip | almost the shade of the panel round it, told apart by its outline | D 04-06 | SCALED |
| Face of the tube, dark | grey-green phosphor behind smoked glass, never black | A 01, 17; V internals | SCALED, darker than in those studio lights |
| Inside metal | yellow chromate, bright, with a slow and faint drift to green and pink | A 08, 09, 12, 14 | SCALED |

## Inside

Code: `open.py` (parts and motions), `inside.py` (metal, supply, card frame), `tube.py` (tube, flyback, plugs), `boards.py` (boards), `inside_art.py` (drawn boards and chip tops), `layout.py` (places).
More short names: **IPB** = VT100 Illustrated Parts Breakdown EK-VT100-IP-004, 1980 (exploded drawings, no sizes),
**N-board, N-parts, N-supply, N-keys** = `muut/kuvat/vt100/` `sisus-ohjainkortti-liittimet-01`, `sisus-purettu-osat-01`, `sisus-virtalahde-01`, `nappaimisto-piirilevy-01`,
**G** = `ebay-2026-12-22/vt100-osat/226067049060/` (advanced video board alone), **M** = `ebay-2026-12-22/vt100-osat/` VT100 monitor board pictures.
Order of removal: MM ch. 5 (5.2, 5.3, 5.4, 5.10-5.15), part names and screws: IPB figs 1-8.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Access cover, captive screws | the closed model's own door ("wort box" in IPB) | IPB fig. 1 items 12, 13; MM 5.2 | as outside |
| Terminal controller board | 261.6 x 264.2, 58 chips, 50-way header, option socket, 19 gold fingers at 3.96 mm (22-way), port housing; stands upright, parts toward the right side, ports at the rear | N-board squared up; direction V 08m10s, A 16; IPB fig. 1 item 10 | MEASURED from chip, header and finger pitch (all give 3.585 px/mm); ports then fall on the outside model within 1.2 mm; distance from the side wall, heights of parts ESTIMATE |
| Version of that board | the 1984 yellow-green board of N; A carries an older green one with the same places | N-board, A 16 | SCALED, difference known |
| Advanced video board | 138.5 x 131, four empty ROM sockets, 18 chips, on four nylon posts over the 50-way header; without the two DIP switches of G, which A does not have | A 16 (fitted), G 01, 02 squared up; IPB fig. 1 item 17 (optional) | MEASURED from chip pitch; stand-off height ESTIMATE |
| Card frame | bent round rods, top and bottom rails with slots, front stop plate with window, row of holes and lower opening, two hex screws, nylon guide | IPB fig. 5; A 16, 17; V 11m10s, 12m20s | SCALED |
| 22-way edge connector and its wires | black block at the front stop, 18 coloured wires round the front edge of the chassis | A 16, 17; V 11m10s; IPB fig. 1 item 7 | SCALED; wire order after A 17, count as visible |
| Backplane | none: the wire harness does its work | IPB fig. 1, MM 5.15 | does not exist |
| Fan | none, cooled through the slots and grilles | IPB (no such part), all interior photos | does not exist |
| CRT chassis | yellow-chromated steel: two side plates with stepped top edges, cross brace, perforated shelf, supply bay with front and rear wall, four corner tabs, four brackets with black plungers, two pressed ribs, clips on the right wall | IPB fig. 2; A 09, 13, 14, 17; V 12m20s | SCALED from the case (A 09), z of the shelf from V 12m20s; sheet thickness ESTIMATE |
| Picture tube | 12 in, face 282 x 224 over the glass, bulb, black coating with bare band, anode cup and red lead, copper deflection coil, neck with rings, neck socket | A 09, 13, 14, 17; V 12m20s; IPB fig. 1 item 4C | height MEASURED (222), rest SCALED |
| Height of the front plungers and their posts | 88 mm, as high as lets the tube be drawn straight out over them | A 17 shows the heads just under the tube | ESTIMATE |
| Tube screws | four, slotted hex head 6-32 | IPB fig. 1 item 5; A 17 | SCALED. MM does not split tube and chassis in the field; the drawing does |
| Monitor board | 175 x 95, hangs upright on the right chassis wall on four nylon stand-offs, wiring edge on top | M from above, squared up; A 13, 14; V 12m20s; MM 5.11 | SCALED (10-way edge at 3.96 mm); part heights ESTIMATE. Make differs from the one in A |
| Transformer on the wall | laminated core with yellow winding above the monitor board | A 13, 14 | SCALED |
| Flyback | white ring winding on a ferrite core, left chassis wall, two hex nuts, bundle of leads | A 12, 13, 14; MM 5.12; IPB fig. 1 item 4B | SCALED |
| Power supply H7831 | board 272 x 138, end plate 143 x 143 with three plungers, DANGER label, blank part label, black mains box behind the outside panel, two perforated gussets | V 12m15s, 13m05s, 13m15s; A 08, 09; IPB figs 3, 4 | SCALED; board length from V 13m15s against the bay; part heights ESTIMATE |
| Supply parts | two blue capacitors, DANGER HIGH VOLTAGE cover over a finned plate, transformer with orange tape, finned plates, four silver capacitors, two red toroids, 18-way gold edge | V 13m05s | places from the solder side, SCALED; resistor values ESTIMATE |
| Base | the closed model's own lower cover; the brass grille seen through it belongs to the chassis; two front posts, ribs at the sides, rear posts | IPB fig. 6; A 17; V 12m00s; N-parts | SCALED |
| Top cover inside | plain, black moulding fixed to it | N-parts; IPB fig. 1 item 14 | SCALED; the two rear channel posts SCALED |
| Serial numbers, dates, inspection stamps | left out | | left out |

### Keyboard (`keyboard.py`, parts in `keyboard_inside.py`)

**N-inside** = `muut/kuvat/vt100/sisus-purettu-osat-01` (all keyboard parts laid out). Order: MM 5.6-5.9; names: IPB figs 7, 8.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Board 54-13404 | 430.6 x 169, 14 chips, resistors, capacitors, regulator, ten wire links, locating notches | N-keys, 46 px to the 19.05 mm key pitch both ways | MEASURED; part heights ESTIMATE; prints cannot be read and are left out |
| Switches | 84 square posts with gold contacts (RETURN has two) in two black frames | N-keys (places), N-inside (heights) | places MEASURED, frame 13 mm and posts SCALED |
| Space bar | own switch, two brackets and the bent equalizer wire | N-keys, N-inside; IPB fig. 8 | SCALED |
| Indicators | seven red LEDs behind the strip, an eighth place empty | N-keys | MEASURED |
| Cable plug J2 | white 5-way header, red-brown plug, black cable, yellow and brown speaker leads | N-keys, N-inside; IPB fig. 7 item 6 | SCALED; route in the case ESTIMATE |
| Speaker | 57 mm, magnet up, in two clips and a rear stop over the slots of the floor, two red push-on terminals | N-inside; IPB fig. 7 item 5; size from the clip slots of the outside model | SCALED |
| Lower shell inside | nine ribs along the rear, one post through the notch of the board, two sloping screw posts, short front ribs, cable clamp | N-inside | places SCALED; heights follow the board, ESTIMATE |
| Captive screws | two, 6-32, up through the posts | IPB fig. 7 item 2; MM 5.6 | places from the holes in the board, SCALED |
| Upper shell inside | plain, two screw bosses | N-inside (right one visible) | left boss ESTIMATE |
| Keycaps | the closed model's own 83 | N-inside shows them pulled off; not a step of MM | as outside |
