# KC 85/4 and its desk set: sources

MEASURED: a published figure. SCALED: read from photos, tied to the measured width of the base unit (384 mm), by a
homography of a flat face or a fitted camera; about 2 %. ESTIMATE: no source gives it.
Photo paths are under `kc85-refs/`; they were compared locally only and none is in the repository.
Short names: A = `photos/227670303004`, B = `photos/860187544638`, C = `photos/327400049411`, D = `photos/227670272670`
(a keyboard alone), F1/F2 = `open-sources/kotelo-edesta-1.jpg`/`-2.jpg`.

V = `kc85-video-refs/kc85`, N = `kc85-lisakuvat/kc85-lisakuvat` (both compared locally only).

Look-alikes kept out: the Busdriver, the D004 floppy disk basis (same case and feet, other front), the dark KC 85/3.

## Base unit

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 384 W x 78.5 H with feet x 257 D mm without covers and buttons | Computer History Museum 102766484: 15 1/8 x 3 1/8 x 10 1/4 in | MEASURED, depth split SCALED from B/05 |
| Two moulded frames | 15 mm deep, 71.5 mm high, corner radius 11 mm, 1.7 mm lip round the panel | F2, B/05, A/05, A/06 | SCALED; 2.5 mm wall ESTIMATE |
| Two bent sheets | upper and lower, 1 mm, meeting under the side rail | A/07, A/12, C/06, C/09 (opened) | SCALED; sheet thickness ESTIMATE |
| Side rails | 12 mm high, middle at 31 mm, rounded ends moulded on the frames, about 1.5 mm proud | A/07, A/12, C/07 | SCALED; projection ESTIMATE |
| Side screws | four a side, 48 mm from the ends, in shallow dimples | A/07, A/12, C/06 | SCALED |
| Vents, top | 4 groups of 4 columns by 12 rows, 15.1 x 3.5 mm, cut through, 8 corners each | B/05 | SCALED |
| Vents, underside | the same pattern, cut through | B/06, A/14 | SCALED |
| Feet | four, 24.4 x 4.4 x 7 mm, on the inner edge of the frames; matching recesses on top for stacking | F2, B/06, A/14 (foot), B/05, C/05 (recess) | SCALED; depth of recess ESTIMATE |
| Front panel | silver aluminium sheet, one dividing line | F2, A/05, A/06 | SCALED |
| Module slots C and 8 | 124 x 19.5 mm openings | F1 (without covers) | SCALED |
| Slot covers | 130 x 25 mm, 6.4 mm proud, notch above and below; a full dark slit in the lower notch, two thin dashes in the upper one | F2 (lower), C/05 (upper), B/05, A/15 | SCALED |
| TAPE and KEYBOARD | round openings 16.4 mm; core 12.6 mm across, 6.4 mm deep; five keyhole slots 3.3 mm long, leaning like a fan, on a pole circle of 7.5 mm over 180 degrees; key on top, earth contact below | F2, N/kotelo-edesta-oc, V/ports/din-tape-keyboard-lahelta (SbiQ9GSDFGU, 0:25) | SCALED; depth ESTIMATE |
| Lamps `lamp_system`, `lamp_power` | 4.4 mm; SYSTEM dark green, POWER dark red while off, both dark in the model | places F2; dark: N/kotelo-edesta-oc, 227281926025/05; POWER lit: C/02, open-sources/muu-pino-etuviisto-1 | SCALED |
| What they tell | POWER: the mains switch is on. SYSTEM: flickers with LOAD and SAVE of the tape and when a BASIC program switches the program distributors V and VI (bit 5 of port 88H); dark in the menu | KC 85/4 Systemhandbuch, page 10 and the table of port 88H (kc85emu.de); dark on running machines in C/02 | MEASURED; lit green #3dff7a ESTIMATE, no photo shows it lit |
| Lamp of the television, `lamp_monitor` | the red mark in key 1, dark red while off | see spectrum/sources.md, "Television" | - |
| What opens | nothing: the slot covers are plain blanks that pull off by hand, kept as panels | F1, F2 | - |
| RESET and POWER keys | 20.5 x 7.3 mm, 8 mm proud | F2, B/05, B/06, C/05 | SCALED |
| Mark, "KC 85 /4", BASIS DEVICE, C, 8, legends and their lines | traced outlines; text in Nimbus Sans, fattened, at the measured places and widths | F2, A/05 | SCALED |
| Rear frames and text | six ruled fields, RFT, MADE IN GDR, maker, 220 V, 50 Hz, 35 W, class II, star, MPF-HF-D03-88, two warnings | C/08 squared up, B/10, B/12, A/10 | SCALED |
| TV-RGB slot | 41.7 x 10.2 mm, board edge over one contact strip, a row of 13 solder pins on the board | C/08, B/11, N/liittimet-takaa-oc | SCALED; depth of the parts and count of pins ESTIMATE |
| EXPANSION-INTERFACE slot | 82.9 x 10.4 mm, bare board edge over two contact strips with a dark block between; two rows of 13 solder pins stand on the green board behind the edge | C/08, A/11 (pins), V/ports/takaa-expansion-interface | SCALED; depth ESTIMATE |
| Cable outlets | round black grommets 9.6 and 13.4 mm | C/08, A/10 | SCALED |
| Behind the vents | a drawn picture above and below: solder side of the boards up to 276 mm from the left, then the dark power supply with its transformer | B/05, A/14, N/sisus-emolevy-alta-oc, V/internals/85-4-avattu-ylhaalta (oC3o5sNCwLk, 7:00) | places of the parts SCALED roughly, the tracks a free drawing |

Left out on purpose: stamped serial numbers, the inventory sticker and the extra hole in the maker's field, which only
the machine of A has. The covers of A and C are yellowed; the colours follow the unyellowed B and F2 and the grey of A.

## Inside

The opened base unit (`open.py`, `boards.py`, `upper.py`, `parts.py`, `psu.py`, `layout.py`, `inart.py`, `tracks_top.py`, `_under`, `_upper`, `_lower`). Main board
4484.880-02902 (B02 on the parts side, L02 on the solder side), upper board 4484.898-02903 (B03, L01). G = three photos of an opened KC 85/4 by Enrico
Grämer on Wikimedia Commons (KC85-4-5, -6, -7); N = `sisus-*-oc`, both boards on both faces (oldcrap.org); B/17 to B/24 = the base unit of B opened from
above and below. The KC 85/2 and 85/3 have other boards; pictures of an 85/3 served only for the way its supply and sheets come apart. Pictures were
used for comparison only; both faces of the boards and every label are drawn.

| Part | What was read | Source | Status |
|---|---|---|---|
| Main board | outline, chips, connectors, small parts, squared up at 0.1 mm to the pixel and tied to the 0.1 inch pin rows | N, G | SCALED |
| Chip markings | UB880D, UB855D, UB857D, U2164D, DL logic from Frankfurt (Oder), V4520D, Tesla MH74S287, PC74HCT04P, B084D; type and date code where legible | N, G | SCALED; a few DL types hard to read |
| ROMs | M2764 and U2732 with a "4.2" sticker, U2364D45 for BASIC; the machine of G has other, handwritten ones | N | SCALED |
| Copper traces of the two boards | both faces of both boards: whole runs traced from the squared-up pictures, joined to their pads and holes; wide copper apart | N | SCALED; stretches under parts, tins or glare (`~` in the tables) ESTIMATE; not checked against a circuit diagram |
| Corrections by hand | blue and grey wires, resistors across chips, yellow wires on the solder side | N | SCALED; courses roughly; those that lie across chips lift off with them |
| Upper board | two 58-way module connectors, three 26-way ribbons, edge connectors at the rear (EXPANSION INTERFACE 30 fingers a side at 2.54 mm, 78 mm), colour circuit, buzzer on the tin of the modulator, spool for the aerial lead | N, G | SCALED |
| What lies in the two tins | closed, not modelled | - | left out |
| Resistor bands, small capacitor values | grouped by colour only | N | ESTIMATE |
| Guide rails | four galvanised channels with a step at half depth, places from above | G | places SCALED; profile, thickness and lugs ESTIMATE |
| Height of the main board (13.5 mm) and the upper board (52.6 mm) | from the lamps, the sockets and the rear slots | closed model | ESTIMATE |
| Heights of parts | usual sizes of the types | - | ESTIMATE |
| Supply: transformer EI 78/840503, 220 V, 15.5 V, 2 A | print, clamps, bobbin | B/24, B/19 | SCALED; heights ESTIMATE |
| Supply: regulator board with B260D | outline, parts, white lettering, heat sink, choke under its cap, mains switch | B/24, N, G | SCALED; small parts between them ESTIMATE |
| Its solder side | gaps in the copper, joints and puddles of solder, number 35525N | B/19 | SCALED roughly |
| Partition, floor strips, side sheet, plastic cover with the fuse | places | B/19, B/24, C/10, G | SCALED; folds and heights ESTIMATE |
| Supply lead | black sleeve with four wires, white plug on the main board | G, N | SCALED; course and length ESTIMATE |
| TAPE and KEYBOARD sockets | round sockets with a square flange, soldered to the main board; the panel has only holes | N, G | SCALED; flange 23 x 23 x 1.5 mm |
| Lugs and shelves of the two frames | corners from above, the rest free | G | ESTIMATE |
| Order and paths of taking apart | from the way the parts hold each other, no service manual found | G, B | ESTIMATE |

Simplified: the mains lead and the aerial lead stay with the rear frame and end just inside it; both are taken to be unsoldered first.
The blue wire of the buzzer ends on the upper board; on the real machine (N) it runs on to the main board. The dark keying pieces that the closed
model shows in the rear slots are not on the real board and are left out of the opened one.
The keyboard and the television stay closed.

## Keyboard

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outline | 296 x 151 mm, corner radius 5.5 mm | camera fits to A/01 and C/03 (296 and 294 mm), proportions B/03, B/04 | SCALED, about 3 % |
| Key pitch | 19.05 mm; the fits give 19.0 to 19.7 | A/01, C/03, B/03 | SCALED |
| Slab and tub | slab 16 mm; tub under it 1.5 mm deep in front, 11.5 mm at the rear, so it stands sloping | D/06, D/07, B/04 | SCALED roughly; heights ESTIMATE |
| 58 keys on the foil, 5 beside it, space bar | places, stadium caps 13.8 x 9.2 mm, collars | B/03, A/15 | SCALED; 3.8 mm height ESTIMATE |
| Legends | drawn strokes, QWERTZ, brown-grey | B/03, A/15 | SCALED |
| Foil | silver, pebbled, dark edge and lines round the keys | B/03, D/02 | SCALED |
| Badge | mark, KC 85, HOME in outline | B/03 (also A/01) | SCALED |
| Label underneath | 77 x 38.5 mm, serial number left out | B/04, A/16 | SCALED |
| Rubber feet, three slotted screws | 7.4 mm; ledge behind the tub | B/04, D/07 | SCALED; the fourth foot, missing in B/04, from D/04 |
| Lead and outlet | grey, 4.6 mm, out of the tub's rear left | B/03, B/04, D/07 | SCALED |
| Plug | black DIN plug, grooved grip; bending relief a tapered sleeve of 25 mm, 9.8 to 7 mm thick, ten shallow ribs, nearly straight | B/04, V/cables/nappaimiston-din-paikallaan (PUW9MJUSeYA, 24:10), C/03 | SCALED; the staggered slits between the ribs are left out |

The other keyboard of the time (C and D: dark badge KC 85 KEYBOARD, red function legends; D even with a jack plug) is
not modelled: B and A show the HOME keyboard with the KC 85/4 and its DIN plug.

## Leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Aerial lead | fixed in the base unit: black sleeve, thin grey lead, black sleeve, white block with a metal plate, two screws and a coaxial plug | C/08, B/11, A/09 | SCALED; block 50 x 28 x 17 mm |
| Mains lead | fixed, black, sleeve at the grommet; runs over the rear edge of the desk, so its flat two-pin plug (A/09) is not shown | C/08, A/10 | SCALED |
| Runs of all leads | free, as they could lie | none | ESTIMATE |

## Television

`shared/tv_fidelity14.py`, shared and unchanged: a British Fidelity 14 inch colour set of the early 1980s, its own table is in
`spectrum/sources.md`. **It stands in for a period East German set**: photos show the KC 85/4 with a Junost 402B
(C/01) and other sets, but not closely enough to model one. MADE IN ENGLAND, 240 V and the English legends on it
are therefore wrong for this desk. Tube radius 580 mm as given there.
Placing (set left, base unit right, keyboard in front): C/02. ESTIMATE of the distances.
