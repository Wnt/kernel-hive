# Commodore 128 desk set: sources

Computer: the flat C128, US keyboard. Drive: 1571. Monitor: Commodore **1902A** (not the 1902, whose case is another one).
Mouse: 1351. Photo folders are local reference only; nothing is copied from them.
Short names: **A** = `ebay-2026-12-22/commodore-128/287785779439/` (02 top, 03 underside, 05 rear, 06 right side, 07-09 the lit 1902A,
10-11 opened; the outline of 04-06 is cut into by background removal and was not measured), **B** = `ebay-2026-12-22/commodore-128/960282222166/`
(1571), **C** = `open-sources-2026-12-22/c128/kotelo-edesta-viisto-1.jpg` (Evan-Amos, CC BY-SA 3.0), **D** = `.../kotelo-sivu-takaa-esite-1.jpg`
(sales brochure: right side and rear), **E** = Wikimedia Commons "Commodore 1570 1571 DSCF0163.JPG" (Museo8bits, CC BY-SA 3.0),
**G** = Commodore 1902A user's guide (cover, pages 5 to 7), **L** = the-liberator.net photos of a 1351, **M** = Wikimedia Commons photo of a
1351 from below (Gestumblindi, CC BY-SA 4.0).

MEASURED = published figure; SCALED = from a photo against a known size; ESTIMATE = no photo settles it.
PENDING numbers are the open photo requests.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 432 W x 324 D x 56 H mm | `open-sources-2026-12-22/c128/mitat-esite-fi.jpg` (sales brochure); cameras of A/02, C and D solved together agree to 1 to 2.6 px | MEASURED |
| Side profile | key slope 15.8 deg, ridge 56 mm, deck 45.5 mm; parting level at 35.3 mm, dropping to the front from y -56 | D side, C | SCALED |
| Deck grooves | 9, pitch 6.08, width 2.45 mm; 8 slotted in 14 segments each, the last blind | A/02, D | SCALED; depth ESTIMATE |
| Bottom vents | 6 groups of 17, 18, 17 slots, pitch 6.2, 34.5 mm long | A/03 | SCALED |
| Badge | 77.3 x 11.8 mm, "commodore 128 / PERSONAL COMPUTER" | C, A/02 | SCALED |
| Power lamp, POWER | slot 15.8 x 2.6 mm, raised word 15.6 mm wide; `lamp_power`, dark grey when off, red when lit | A/02, C (both unlit) | SCALED; lit colour ESTIMATE, that of the 1571, which has the same kind of lamp |
| Keys | 92, 19.05 mm pitch, wells for 4 groups on top, main field and pad | A/02, C | SCALED; cap height and dish ESTIMATE |
| Key legends | drawn: tops in ink, fronts in grey with colour names and 62 graphic symbols, each compared with the photo | C, A/02 | SCALED |
| Control ports 1 and 2 | two DE-9 male, 9 pins, 32.2 mm apart in a sunk side panel | A/06, D | SCALED |
| Reset, power switch | button in an 11.0 x 10.6 mm hole; rocker in a 14.4 x 15.0 mm hole | A/06, D | SCALED; rocker profile ESTIMATE |
| Power socket | square, one corner cut off, five blades and a key slot, in a 20.5 x 16.9 mm opening | A/06 | SCALED |
| Expansion port | opening 72.8 x 23.4 mm, 44-contact slot | D, A/05 | SCALED; depth of the slot ESTIMATE |
| Cassette port | opening 52 x 14.9 mm, board edge with 6 contacts, key after the second | D, A/05 | opening SCALED; contacts 3.96 mm pitch, count from the port's standard |
| Serial, video | 6-pin and 8-pin DIN, rings 18.8 mm | D, A/05 | SCALED |
| L-H switch | opening 10.7 x 8.6 mm; slide switch inside | D | opening SCALED; switch ESTIMATE (the seller's machine is modified here) |
| RF output | RCA jack | D (A/05 has a modified board with a DIN socket) | place SCALED; jack ESTIMATE |
| RGBI | DE-9 female, two hex nuts, opening 36.1 x 18.8 mm | D, A/05 | SCALED |
| User port | opening 78.3 x 15 mm, board edge with 12 contacts | D, A/05 | opening SCALED; contacts as for the cassette port |
| Raised words by the ports | EXPANSION PORT, CASSETTE, SERIAL, VIDEO, L-H, RF, RGBI, USER PORT, CONTROL PORT 1 and 2, RESET, ON, OFF, POWER, I, O in a plain sans with a round O | C, A/05, A/06, D | widths SCALED; letters drawn by eye |
| Label below | 50 x 50 mm with UL and CSA marks and part number 310418-01; serial number and date left blank | A/03 | SCALED |
| Feet, screws | 4 round feet in 14.4 mm cups, 3 front screws, one deep screw hole in the middle | A/03 | SCALED |
| Rear lower edge | bevel 5.5 mm deep, whole edge at the cassette and user ports | A/03 | place SCALED; height of the bevel ESTIMATE |
| Opening | upper shell turns up about the rear edge, keyboard leaves its underside | A/10, A/11 | order from photos; 70 degrees ESTIMATE |
| Screw post, bosses | middle post and three front bosses stand in the lower shell, two posts in the rear corners | A/10, A/11 | places SCALED from the screw holes; heights ESTIMATE |
| Inner wall | 2.5 mm shell | - | ESTIMATE |

## 1571

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 216 x 76 x 346 mm | C64-Wiki, 1571 | MEASURED (secondary source) |
| Front | lever, slot 137.8 mm, finger notch 29.9 mm, two lamps, raised POWER and DRIVE, emblem 12 mm, plate 45.4 x 9.4 mm | E, B/01, B/08 | SCALED |
| Lamps | `lamp_drive_power` red, `lamp_fd0` green, both dark grey when off (B/08) | 1570/1571 user's guide (ftp.funet.fi): "red power-on light", "green drive light", flashing = error; POWER lit in `open-sources-2026-12-22/c128/muu-1571-1541-edesta-1.jpg` | read; shades ESTIMATE |
| Lever | `lever_fd0` turns a quarter counter-clockwise about the shaft at its upper end and then lies along the slot, pad to the right; shown shut, pointing down; no flap in the slot | the same guide; open in B/01, B/08, shut in `muu-1571-1541-edesta-1.jpg` | seen |
| Top grooves | 12, pitch 6.1 mm, 11 slotted | B/02 | SCALED; 7 segments per groove ESTIMATE |
| Rear | IEC C14 inlet, rocker "1-on / 0-off", two 6-pin DIN, switch window | B/04, B/09 | SCALED; rocker top text partly hidden in the photos |
| Vents and label below | three columns on a 7.1 mm grid; 52 mm label, all its text read from the photo with its own spellings, serial number left blank | B/03, B/05 | SCALED |

## 1902A

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size, tube | 350 W x 320 H x 387 D mm; 13 in tube | G page 7 | MEASURED |
| Front | frame, sunk bezel, strip with door, mains button and lamp | G cover, A/07 to A/09 | SCALED; colour ESTIMATE, PENDING: request 72 |
| Lamp | `lamp_monitor` in the mains button, red when lit | A/07 to A/09 (lit) | SCALED; colour when off ESTIMATE |
| Door over the controls | `door_monitor`, 172 mm wide, falls forward on its lower edge, a cheek at each end; behind it six knobs, RGB and GREEN buttons, small lettering | front drawing on G page 4; knobs and buttons in A/07; the two agree within 1 mm | places SCALED; depth of the bay 25 mm, knob length, shape of the cheeks and the angle of 88 degrees ESTIMATE; "tint" and "volume" are not certain in the drawing, the other names follow its text |
| Picture tube | drawn on the curved glass, radius 570 mm, middle 27 mm behind the front | A/07, A/09 | radius ESTIMATE |
| Picture size | the plain border falls behind the mask: 79.5 % of the picture width and 76.6 % of its height show, the whole 80 x 25 text area among them; top text line 44 % of the glass width | A/07 | width SCALED; line pitch 3.4 % of the glass height against 4.1 % in A/07, so that all 25 lines stay in view |
| Badge, model name | "commodore" plate 43.5 x 9.3 mm; "VIDEO MONITOR / MODEL 1902A" | G cover, A/08, A/09 | SCALED |
| Rear panel | slide switch, two RCA, 8-pin DIN 1, 6-pin DIN 2, second slide switch, four trimmers | drawing on G page 5 | places SCALED; colours and small print ESTIMATE, PENDING: request 70 |
| Mains lead | leaves from the square at the left of the drawing | G page 5 | ESTIMATE, PENDING: request 70 |
| Vents | two rows over the bends, tub 18, 13 on each flank corner | G page 5 | count from the drawing; depth ESTIMATE, PENDING: requests 70, 71 |
| Sides, top, rear depth | plain walls; top bends down 312 mm from the front | - | ESTIMATE, PENDING: request 71 |
| Plinth | whole in front, two 42 mm feet at the rear | G cover, G page 5 | SCALED; length of the channel ESTIMATE |

## 1351

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Size | 67 W x 109 L x 25 H mm | width and height: Computer History Museum; length from M | MEASURED; length SCALED |
| Top | flat plateau, long rear slope, two buttons 14.4 x 24 mm | L (oblique) | SCALED, slopes ESTIMATE; PENDING: request 73 |
| Underside | raised plinth, 4 pads, 2 screws, label, ball cover (grips and grooves drawn as light and shade) | M, L | SCALED |

## Leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Mouse plug | DE-9 female, 33 x 15.6 mm, 7 ribs, ringed relief, in control port 1 | L, M | SCALED; PENDING: request 74 |
| Serial bus lead | 6-pin DIN at both ends, computer to drive | common Commodore lead | ESTIMATE |
| RGBI lead | DE-9 at the computer, 8-pin DIN in socket 1 of the monitor | G (which sockets) | plug shapes ESTIMATE, PENDING: request 75 |
| Power leads | square plug at the computer, IEC C13 at the drive, fixed lead at the monitor; first stretch only, supply not modelled | - | shapes ESTIMATE |

## Inside

The board is marked W-7794V-0; its ASSY number was not read. Photos were compared locally only; board and labels are drawn from `layout.py`.
**N** = dreamcast.nu, "Commodore 128 disassembly" (case, shield, board and keyboard of one machine); **W** = Wikimedia Commons "C128mobo.jpg"
(CC BY-SA 2.5, a board alone with the video can open); **Q** = calaqulator.blogspot.com, "Commodore 128 teardown"; **F** = ifixit teardown 216013;
A/10, A/11 = the opened machine in A.

| Part | What | Source | Kind |
|---|---|---|---|
| Main board, upper side | outline, places of all parts, silk screen, chip markings | N, W (cameras fitted, render laid beside the photo) | SCALED; reference numbers of the small parts and the smallest markings ESTIMATE |
| Tracks | areas and direction of the visible bundles, not each connection | W | SCALED areas, tracks simplified |
| Solder side | pads follow the parts, tracks made up | none | ESTIMATE |
| Video chip | 8566, the version for European television | W | marking read; the closed model has a US keyboard, so the two come from different markets |
| Video shield can | walls, partition, lid with rows of small holes | N, W | SCALED; marking on the oscillator ESTIMATE |
| Metal strip round the board | left side, front, corner plates | N, W | visible edges SCALED, but brought in by 2 to 3 mm at the left and right to clear the sloping walls; the part underneath ESTIMATE |
| Top shield | outline, holes 8.6 and 14 mm across, 11 strips bent down on the chips, five screws, earth screw at the front right | N | SCALED; heights ESTIMATE |
| Keyboard, rear | brown board, screws, tabs, soldered row and clip of the lead | N, Q, F | SCALED; ten of the sixteen wire jumpers ESTIMATE |
| Keyboard lead | 25 wires to a two-row plug, braided earth strap | N, F | SCALED; which pin is empty and the order of the colours ESTIMATE |
| Power lamp | small board in the upper case, three wires | N | SCALED; its lead ESTIMATE |
| Base inside | three posts, front bosses, ribs, vents | N | SCALED; stops under the board ESTIMATE |
| Walls round the sockets | thinned from the inside, outer lip as in the closed model; the rim runs unbroken over all openings, so the board has to be worked out sideways and forward before it can rise | N | recess at the aerial socket seen, its size and the other recesses ESTIMATE |
| Way the board comes out | left 1.6 mm, forward 2.3 mm, up 3.9 mm, left 1.7 mm, up | clearances of the model | ESTIMATE |
| Upper case inside | long ribs, cross ribs, six posts | N, F | SCALED; heights ESTIMATE |
| Case screws | three at the front, two at the rear, one in the middle post | A/03, N | places SCALED; lengths ESTIMATE |
