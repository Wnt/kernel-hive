# Honeywell VIP7801 (Multics station, id `vip7801`): what each detail is modelled from

Code: `model.py`, `case.py`, `rear.py`, `keys.py`, `art.py`. Machine frame in millimetres: x to the
viewer's right, y from the front lip (0) to the rear, z up from the lower edge of the pale cabinet (black pan and feet 25 mm below it).
Photos are private references: named here by path, neither in this repo nor on any page.

Short names, all in `open-sources-2026-12-22/dps8/` unless a path is given:
**D** = `nayttopaate-vip7801-datapro-s15.jpg` (Datapro C25-480-101, July 1978), the only photo found that is captioned VIP 7801;
**S1**..**S9** = `ebay-2026-12-22/dps8/189011384394/01..09.webp`, a VIP 7814 of 1982: 12 in member of the same family;
**K1**, **K2** = `nayttopaate-vip7800-1.jpg`, `-2.jpg` (Honeywell press photos, "VIP7800"), used for the keyboard only;
**L** = `sisar-vip7300-nappaimisto.jpg`, keyboard of the sister VIP7300 with legible legends;
**W** = `mitat-vip7200-p014.jpg`, dimension drawing of the older VIP7200; **B** = Multics Technical Bulletin MTB-460.

SCALED = read through a solved camera. Cabinet: S1, S3, S4, S5, S8, S9 solved together, points within 6 px of 1600, most within 3; the
scale is set so that the width is W's 460 mm; the jackscrews of the 25-way sockets, 47.04 mm, then come out 2 % too wide. Keyboard: K1, K2 and D
solved each from the 19.05 mm key pitch, most points within 2 px, worst 5. **Whatever comes from S is measured on a sister model: for the VIP7801 itself it is an ESTIMATE**,
except where D shows the same thing (marked "D agrees").

## Which cabinet is the VIP7801's

| Photo | Evidence | Verdict |
|---|---|---|
| D | caption; text: 12 in monitor, detachable keyboard | the model: pale frame round a square-cornered black panel, thin pale line right of the screen, name lower right, no controls in front |
| S | front the same as in D: frame 439 wide at the bottom and 408 at the top in D (443 and 413 in S), same line, same place of the name | cabinet modelled from these |
| K1, K2 | by the key pitch the black front is 497 mm wide and the glass near 15 in; switch, lock and brightness in front, no pale frame | the 15 in cabinet (VIP7802/7805), NOT used for the display unit. K1 had been noted as the base picture for the VIP7801; measured, it does not match D |
| `sisar-vip7300-paate-edesta.jpg` | same front in colour | agrees with S |

## Does it suit a Multics site?

B (1 October 1980) builds a Multics editor on "those keys on a VIP7801 terminal labeled f1 through f12". The Multics terminal-type sources list
vip7801 as another name of vip7800, together with vip7300 and vip7814. No photo of a VIP7801 in a Multics room was found.

## Display unit

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 460 W x 344 H (with pan and feet) x 450 D | S; W: 460 x 333 x 445 | SCALED, sister |
| Front | leans 15.1 deg, 443 to 413 wide, corners r 9 | S; D agrees within 5 mm | SCALED |
| Frame | rounded rim, 6 wide, step of 3.5 down to a ledge, 13.7 in all | S1, S2, S9; D agrees on the width | SCALED, depth 3-5 |
| Black panel | 414 to 388 wide x 212, square corners | S, D | SCALED |
| Black panel's surface | near black, matt | S shows it smooth and slightly shiny | CHOSEN: with the real gloss the hall's lamp turned it pale grey seen from straight ahead |
| Mouth of the tube | 272 x 200, corners r 9 | S9; D 266 wide | SCALED |
| Pale line | x 107, 1.5 wide | S9; D 105-110 | SCALED |
| Name | 71.6 wide, gold-cream, base 27 up the slope | S9; D 69 wide | SCALED; colour from S |
| Set-back foot | 40-45 behind the lip, 76 high | S3, S4, S8; W 44.4 | SCALED |
| Seam front frame / hood | parallel to the front, 77 behind it | S4, S8 | SCALED, sister |
| Roof | falls from 319 to 224, slightly convex, flat across | S4, S5, S8; W draws the same | SCALED, sister |
| Flanks | lean in 3 deg, bowed in plan: 229 half width in front, 213 behind | S4, S5, S8 | SCALED, sister |
| Roof slots | 21, pitch 10.2, 27 long | S5 | counted, SCALED, sister; right end PENDING |
| Black pan | 414 x 377 x 20 with four feet | S4, S8, S9 | SCALED; feet's place, air slots below ESTIMATE (W: "air in" below) |
| Rear panel | 27 slots, power module, raised name 234 wide in a double line | S5, S6 | SCALED, sister |
| Power module | red rocker with a hollow upper and a round lower half, openings with rolled edges, I, O, POWER, lamp hole, sunk inlet with wire bail, 115V, quarter-turn screw | S6 | SCALED, sister |
| Socket plate | S1 slide switch, L1, S2-S4 ten-way switches, J1 KEYBOARD, J2 PRINTER, J3 DATA SET | S5, S7; Datapro: RS-232-C port, auxiliary port for a printer, rates and parity set by switches | layout and texts from the sister model, ESTIMATE for the VIP7801 |
| Lamp `lamp_supply` beside POWER on the rear | green lens deep in its hole; lit while the power supply works | S6 shows the dark green lens | place and colour SCALED, sister; meaning from the word beside it |
| Lamp `lamp_test`, L1 beside the switch TEST / NORMAL | in a dark hole; belongs to the self-test, normally dark | S5, S7: only the hole and its name can be seen | red and its meaning ESTIMATE |
| Positions of the ten-way switches' sliders | arbitrary | - | ESTIMATE |
| Left out | S's two inventory stickers, its rating text and the FCC line along the lower edge | S5, S7 | the numbers are private, the notice is later than 1978 |
| Hood lifts off, two screws in the rear panel | - | screws in S5; no photo of an open one, the patents under "Inside" do not show how the hood is held | ESTIMATE |
| Mains cord and plug | black, moulded, three-pin | inlet in S6 | ESTIMATE |

## Glass

| Item | Value | Source | Status |
|---|---|---|---|
| Tube | 12 in; white P4 or green P31 | Datapro | MEASURED (published) |
| Outline seen | 243 x 171, corners r 10, sides bowed 2 | S9, S2 | SCALED |
| Radius of the face | 500, sphere; middle 9.5 behind the front, corners 31 | edges from S; radius as on the station's VIP7201, a 12 in tube too | edges SCALED, radius ESTIMATE |
| Colour | dark, faintly green, #343c36, over the whole glass | as `dps8`: S shows an unlit tube, mid grey-green, on which the station's amber picture cannot be read from 1.5 m | CHOSEN for legibility; one tone to the rim, so the picture has no visible edge |
| Lit area | 200 x 150, middle of the glass | 4:3; S1 shows text in the same field | ESTIMATE |
| Picture | the station's own, amber | - | shown as it is; the real tube was white or green |

## Keyboard

| Item | Modelled | Source | Status |
|---|---|---|---|
| Keys | 108 = 20 + 60 + 13 + 15, places and widths | K1, K2, D | counted, SCALED |
| Case | 482 x 234, deck 225 deep, front face 27, rear 87 high | K1, K2 (W's older one: 454 x 203 x 78) | outline SCALED within 5; height and rear face ESTIMATE |
| Slope | 12.5 deg | lower edge in K1 13.4, in K2 8.6; W about 17 | ESTIMATE |
| Black foot | recessed, 12 high with its rubber feet | K1, K2 (shadow gap); W | ESTIMATE |
| Black strip | 428.6 x 43, twelve labels, POWER ON, DATA SET READY with lamps | K1, K2; words from L | SCALED |
| Lamps `lamp_power` (POWER ON) and `lamp_dsr` (DATA SET READY) | one LED under each word: green = the terminal has power, red = the modem or host answers on the data line | lit in `ref/vip7801/vip7300-bo1810-02.jpg`: POWER ON green, DATA SET READY red; green and red LED at the same places in `vip7300-keyboard-05.jpg` | place SCALED, colours from the sister model |
| Lamp in CAPS LOCK | none: a wide plain key | `vip7300-keyboard-05.jpg`; the BO1810 has a narrow stepped key with a red lamp instead | from the sister model |
| Legends of typing keys and pad | as on L | K1 and K2 agree where they can be read | from the sister model |
| Function keys F1-F12 | as on L | B: f1 to f12 on a VIP7801 | MEASURED (text) |
| CTL left of SHIFT, ESC between SHIFT and LF, PRINT and AUTO LF, CLR TAB SET, DEL CHAR INS, DEL LINE INS, SEG down SCROL, SEG up SCROL, arrows, HOME, CLEAR RESET (INIT in front), TRANSMIT | places as on two VIP7300 keyboards with the same 108 keys | `vip7300-bo1810-02.jpg`, `vip7300-keyboard-05.jpg` agree; not legible in K1, K2 except CLEAR | from the sister model, ESTIMATE |
| Blank key left of 1, three blank keys after TRANSMIT, LOCAL, EOP ERASE EOF, blank red key, TEXT FORM, blank, ATTRB | as on the BO1810 | the two photos differ here: keyboard-05 has DEL, READ, WRITE, FILE, REMOTE, LINE ERASE PAGE, BREAK, MSG LINE, TEXT FORM, FIELD ATTRB | ESTIMATE |
| Red on CLEAR RESET, TRANSMIT and the upper right key | - | both VIP7300 photos; K1 and K2 are black and white, red and dark grey print alike | ESTIMATE |
| Cord | round, from the rear to J1 | W (cord at the rear); Datapro: detachable, up to three feet | route and thickness ESTIMATE |
| Place | rear edge under the lip | D, K1 | as in the photo |

## Reference views

| View | Photo |
|---|---|
| `ref_front`, `ref_oblique`, `ref_corner` | S9, S1, S3 |
| `ref_left`, `ref_right`, `ref_rear` | S4, S8, S5 |
| `ref_keys_a`, `ref_keys_b` | K1, K2 (keyboard only) |
| `ref_datapro` | D |

## Inside

Code: `open.py` (parts and motions), `layout.py` (places), `inside.py` (base, chassis, supply), `logic.py` (logic unit),
`tube.py` (tube, monitor board), `kbd.py` (key switches), `inart.py` (drawn boards).

No photo of an opened VIP7801, or of any opened display unit of its family, was found. The main units and their places come from drawings:

- **P1** = US patent 4 387 951, "CRT display terminal with a removable power supply" (Honeywell, filed 29 June 1981, issued 14 June 1983), figs 1 to 4
- **P2** = US patent 4 388 671, "Cathode ray tube display terminal having an enclosure for protection of a logic board" (same dates), figs 1 to 6
- **KB** = photos of an opened VIP7300 keyboard, bitsavers.org `pdf/honeywell/terminal/VIP7300/keyboard/`
- **V72** = photos of an opened VIP7200, the older model: `nayttopaate-vip7200-sisus-1.jpg`, `-kuvaputki-1.jpg`

P1 and P2 name no model. They fit this family: the drawn cabinet has the same shape, and its rear has the same features in the same places as S5 and S6 (VIP7814):
rocker switch above a sunk mains inlet with a wire handle that the plug traps, fastening screw at the edge of the moulded back, a low tray with sockets below, a catch in
the middle of its sill. They are three years younger than the first VIP7801. P1 says that an earlier version of the modular terminal had a finger hole
in place of the wire handle, so the first VIP7801 may have differed there.

The rear is put together from two models: the socket panel is the VIP7814's (S5, S6), while the drawn logic unit has the order of sockets of a VIP7300.
No photo shows the back or the logic unit of a VIP7801, and it is not known whether the machine of 1978 had this logic box.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Power supply | closed sheet-metal box behind the moulded back; comes out to the rear after one screw; rail on the wall beside the tube; contact board in front | P1 figs 2, 3 and text | place and form from the drawing; 81 x 122 x 272 fitted to the joint in the rear panel, ESTIMATE; what is in the box is not shown, so it stays shut |
| Mains plug traps the wire handle | text of the part | P1 fig. 4 and text | as in the source |
| Connector of the supply, wire bundle down to the base | upright, front end of the bay | P1 fig. 2 | place SCALED; number of contacts and colours ESTIMATE |
| Chassis | deck, wall between tube and supply, side panel on the tube's other side, rear plate | P1 fig. 2, P2 fig. 2: "upper chassis", "side panel" of sheet metal | side panels as drawn; outline and holes ESTIMATE |
| Slides in the base, fixed connector at its front | pair on the side walls; connector on the left as seen from the front | P1, P2 fig. 2 | place SCALED, sizes ESTIMATE |
| Logic unit | plastic box in two halves, 388 x 359 x 57, slides out to the rear | P2 figs 2, 3, 5 | width and depth fitted to the tray; about square as drawn; colour ESTIMATE |
| Upper half | slots front to rear: a row side by side along the front, five rows across the middle, short ones round the screw, a narrow groove and two columns on the supply's side; well for the one screw, window with a small lid, five square holes along the rear edge | P2 figs 3, 6 | SCALED; the rows that fig. 3 only hints at with dashes have an ESTIMATED number of slots |
| Lower half | ribbed floor, one slot front to rear in each bay beside the walls, two openings in the front edge, runners, gussets, boss with the thread, catch in the rear edge | P2 fig. 5 | SCALED; the slots by the wall that fig. 5 hides, and the right end of the connector's opening, ESTIMATE |
| Logic board | connector panel at the rear, contact fingers at the front, hole in the middle, earth springs, rows of chips | P2 fig. 4 | main features SCALED; number (113), kinds, sockets and places of the chips, tracks on both sides and the colour of the board ESTIMATE, no print on them |
| Microprocessor | one 40-pin chip among three | Datapro: Motorola M6800 | that it has one is known; its place ESTIMATE |
| Character memory | plug-in upright card with two chips, long side front to rear | P1 fig. 2, P2 figs 2, 3, 4 | place and direction SCALED, size ESTIMATE |
| Picture tube | usual 12-inch 90-degree bulb behind the closed model's glass, coil, neck socket, anode cap | P1, P2 fig. 2: tube beside the supply, neck to the rear; Datapro: 12 in; V72 | place from the drawings; bulb, coil and mounting ears ESTIMATE |
| Monitor board | upright beside the neck: high-voltage transformer, two power transistors, small parts | V72 only | ESTIMATE; neither patent shows it |
| Where the parts lie on the table, and the turn of the terminal at the start | the unit turns its rear to the left, everything is laid out on a table of 1.76 x 1.08 m | - | free layout, chosen to fit the museum's niche; only the direction in which supply and logic unit leave the cabinet follows P1 and P2 |
| Hood off, tube out to the rear and up | - | - | ESTIMATE |
| Key switches | black plate, 108 switches, board that reaches out behind it with a 40-pin chip, ribbon connector, green and red lamp on black stand-offs | KB; places read from one photo | SCALED on the sister model; print on the board only as far as KB can be read, lot number left out |
| Underside of the key board | green, a row of four soldered pins under each key, tracks, black label with the maker's name | `vip7300-keyboard-09.jpg`, `-10.jpg` | pins and label as in the photos; course of the tracks and small pads ESTIMATE; catalogue and serial numbers left out |
| Four posts in the keyboard's foot | - | - | ESTIMATE |
| Tube leads | socket of the neck, cup of the high voltage and coil plug come off the tube and stay on the monitor board | V72 | ESTIMATE |
| Ribbon in the keyboard's foot | from the cord to a plug | connector in KB | ESTIMATE |
| Fan | none | none in P1, P2 | not shown, so not modelled |


Corrected 26 December 2026 against `vip7300-bo1810-04.jpg` and `vip7300-keyboard-01.jpg`, -03: J1 is a male connector with 25 gilt pins, J3 has a mid-grey
face with 25 dark holes, and the function and cluster keys are a neutral mid grey.
