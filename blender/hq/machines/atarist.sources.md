# Atari 1040STF, SM124 and STM1: sources

Photo paths are under `ref/` of the modelling folder (local comparison only, never in this repository).
A = `ebay-2026-12-22/atarist-osat/168936843873` (US 1040STF, the machine modelled), B = `.../atarist-osat/168857860905`,
C = `ebay-2026-12-22/atari-st/168894375316`, D = `.../atarist-osat/267329181455` (opened case), M = `ebay-2026-12-22/atari-st/117445249241` (SM124, 1990 print),
N = `.../atarist-osat/377633434698` (SM124, 1987), P = `.../atarist-osat/257897194210` (mouse), Q = `.../atarist-osat/287742924080` (mouse),
R = `.../atarist-osat/168925262238` (mouse picture only; its computer is an STFM), L = `muut-lahteet-2026-12-22/atarist` (second set: 1040STF, SM124, STM1).
Files `L sisar-stfm-*` show an STFM and are not followed for the rear panel.
"Fit" = camera fit over several photos of the same unit, then the plane rectified to millimetres. Scale of the computer: the catalogue width and the
D-sub screw spacings; scale of the monitor: the catalogue width.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case size | 476 W x 292 D x 70 H mm (18.75 x 11.5 x 2.75 in) | myoldcomputers.com atari_1040st.htm, rigpix.com atari_1040ste.htm; fit over A 01, 08-12, 19 and C 03 gives 70.2 high | MEASURED (catalogue), confirmed by fit |
| Side profile | deck 12.8 degrees, strip 12.0 degrees, seam from z 24.5 to 50.9, grooves 2.2 mm | fit A 08, A 09 | SCALED |
| Case halves | top moulding (rear block, strip and deck in one), lower tray; seam round the deck, step at the rear panel | A 08-12, D 01-06 | SCALED; wall thickness ESTIMATE |
| Top grille | diagonal ribs at 45 degrees, 7.17 mm pitch, 3.0 mm deep, flat flank towards the user and steep back with the openings, so that slots show from the rear and left only; wraps over the rear edge; three rows of slots, rows two and three with solid stripes of three grooves | A 01, 04, 08, 10-12, 15, C 03, L nappaimisto-1040stf; pitch by autocorrelation | SCALED; depth ESTIMATE |
| Key block | US layout, 94 keys, 19.05 mm pitch, one-piece L-shaped Return; tops hollowed across by 1.2 mm, which bends the front edge, space bar plain | A 01-07, 13 | SCALED on the pitch; depth of the hollow and the Return key's hollow ESTIMATE |
| Key legends | grey-brown grotesque, top left; eight-armed asterisk, keypad signs 4.2 mm wide | A 01-07, 13 | SCALED |
| Function keys | ten slanted keys F1-F10, 29.4 mm pitch, 45 degrees, wrapping over the strip's front edge, cream legends | A 01, C 03 rectified, L nappaimisto-1040stf | SCALED |
| Badge | silver parallelogram 102 x 10 mm, silver fuji, blue ATARI, silver 1040ST with a raised F | A 03 straightened and traced | SCALED |
| Lamps `lamp_power`, `lamp_fd0` | slanted 10.5 x 1.8 mm slots: power (deck, lower left), drive (strip, right) with a moulded disk mark; dark while off, both red when lit | places A 01-03, C 03; power lit red ebay-2026-12-22/atarist-osat/178528218824/01; red of the drive lamp A 03 | SCALED; shades ESTIMATE. Other units have a green power lamp and an orange drive lamp (groups.google.com, comp.sys.atari.st) |
| Modem | DB-25 male, 2 jack nuts, window 54.5 x 14.5 mm | A 12, 15 rectified; L liittimet-takaa-1040stf | SCALED |
| Printer | DB-25 female, 2 jack nuts, window 54.5 x 14.5 mm | A 12, 15; L liittimet-takaa-1040stf | SCALED |
| Hard Disk | DB-19 female (10 + 9), plain flange holes, window 47 x 14 mm; bright tin flanges, blue-grey face with black holes | A 12, 14 | SCALED |
| Floppy Disk | 14-pin DIN socket, 21.5 mm opening | A 12, 14; L liittimet-takaa-1040stf | SCALED |
| Monitor | 13-pin DIN socket (4 + 4 + 4 + 1), 18 mm opening | A 11; L liittimet-takaa-1040stf | SCALED |
| Mains switch | black rocker in a 29 x 8.5 mm slot, white dot, O and I moulded beneath | A 11, 17 | SCALED |
| Mains inlet | IEC C14, three pins, 31 x 22 mm | A 11; L liittimet-takaa-1040stf | SCALED |
| Reset | cream square button in a 7 x 7 mm hole | A 11, 16 | SCALED |
| Rear marks | moulded picture above and name below each port: Modem, Printer, Hard Disk, Floppy Disk, Monitor, Power, Power, Reset | A 11-12, 14-17 | SCALED |
| MIDI | two 5-pin DIN sockets, 18 mm, Out at the rear, In in front; moulded Out, note, arrow, Midi, note, arrow, In | A 08, 23 | SCALED |
| Cartridge | 58 mm opening, 43 mm edge connector with 40 contacts (2 x 20, 2 mm pitch), open downwards and to the side; metal cheeks and a metal plate under the connector | A 08, 23, B 07, 16 | SCALED; depth ESTIMATE |
| Dust flap `flap_fd0` | the grey panel across the slot, two cut lower corners, 7 mm behind the rim; hinge at its upper edge, swings inwards 84 degrees in 0.2 s | A 18 | seen; depth, angle and time ESTIMATE |
| Behind the flap | dark room of 48 mm with two guides, hub and head arm | usual 3.5 in drive | ESTIMATE |
| Eject button `button_eject` | goes in 2.5 mm, opens the flap | A 18 | travel ESTIMATE |
| Drive front | two stepped finger notches round the disk slot, light rim, slanted eject button, moulded disk mark (B has another make of drive with a slanted notch; A is followed) | A 09, 18 | SCALED |
| Mouse and joystick | two DB-9 male in a recess of the underside, facing forward; 1 (joystick) nearest the side, 0 (mouse or joystick) beside it, 32 mm apart; bay 69 mm wide, 3.3 mm inside the front foot's middle; sockets sunk in openings that reach the metal roof; foot on a rounded boss | A 19-20, B 15, L kotelo-pohja-1040stf | SCALED |
| Underside | 45 degree slots, three rows, 5.6 mm pitch; 4 feet 13.5 mm; 7 square and 4 round screw holes | A 19 rectified; L kotelo-pohja-1040stf | SCALED |
| Rating label | 201 x 49 mm in a recess, US text; serial number left blank | A 19, 21-22 | SCALED |

## SM124 monitor (1987 version)

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Size | 325 W x 282 H x 307 D mm | crtdatabase.com atari-sm124-mt-9 gives 325 x 307 x 282 as W x H x D; the fit over M 03-05, 08 and N 02-04 shows the last two are exchanged there | MEASURED (catalogue), order by fit |
| Front frame | nearly flat, slightly bowed face with a tight edge, 4 mm round; corners 20.5 mm, 22 mm at the seam | M 04, 08, L naytto-sm124-edesta, naytto-sm124-sivu-ja-din-pistoke | SCALED by eye |
| Tube | 12 in (310KAB4), glass radius 505 mm, leaning back 5 degrees; bezel lip runs back to the glass; opening 222 x 160 mm | crtdatabase.com; camera fit on the lit monitor in B 03, whose picture edges bend: radius 488-520 mm over the assumed depths and leans, 0.5-0.7 px left over; opening M 05 rectified | tube size MEASURED, radius and opening SCALED, depth of the glass ESTIMATE |
| Picture | 196.4 x 119.5 mm on the curved glass, dark border round it | same fit, B 03; also B 02, N 05 | SCALED |
| Badge | sunk slanted panel 118 x 11.7 mm: silver fuji and SM124, blue ATARI; green lamp at the right (`lamp_monitor`, lit in B 02-03, dark green while off) | B 03 fitted, N 05, L naytto-sm124-edesta; letters traced from M 06-07 | SCALED; panel is a drawn line, not sunk |
| Controls | Brightness, Contrast, On/Volume wheels, 28 mm, 38 mm pitch, finely knurled | N 02 rectified, L naytto-sm124-sivu, naytto-sm124-nupit | SCALED |
| Vents | side (user's left) 6 x 16; rear 2 blocks of 3 x 21; step behind the front box 2 rows of slots | N 03-04, M 03, 08, L naytto-sm124-takaa | SCALED |
| Rear | label recess, stepped recess with screw, IEC inlet, square strain relief of the captive video cable, moulded Power and Video | N 03 rectified, L naytto-sm124-takaa | SCALED |
| Rear label | 243 x 65 mm, grey with white text; serial number and date left blank | N 03, L naytto-sm124-takaa | SCALED |
| Stand | 280 W x 240 D mm, four feet; underside grid left out | N 02-05, M 05 | SCALED |
| Video plug | round grey-beige body with ribbed grip and spiral strain relief, steel shell 13.2 mm | L naytto-sm124-takaa, naytto-sm124-sivu-ja-din-pistoke | SCALED on the DIN shell; pin side PENDING: request 16 |

## STM1 mouse

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Size | 62 x 100 x 34 mm | proportions Q 03, L hiiri-stm1-*; scale from the DE-9 plug in Q 01 | SCALED, height ESTIMATE |
| Shape | two flat slopes meeting at the button seam, two buttons, slanting side seam, long edges rounded by about 6.5 mm, palm shell with an upright end that overhangs the set-back base by about 6 mm, moulded fuji, ribbed strain relief | P 02, 04, Q 02, R 09, L hiiri-stm1-sivu, -ylhaalta, pistoke-stm1-de9 | SCALED |
| Underside | 4 white pads, 2 screws, label (serial number blank), stepped ball ring and door with its notch drawn as relief, two ribbed grips | P 01, Q 03, L hiiri-stm1-pohja | SCALED |
| Plug | 9-hole D plug, moulded grey-beige body with fuji, five grip ribs and slotted strain relief | P 03-04, Q 01, L pistoke-stm1-de9, hiiri-stm1-ylhaalta-pistoke | SCALED |

The joystick bay's wall slopes and depth are ESTIMATE from B 15 and A 19-20.

Cables: lengths and their course on the desk are ESTIMATE. Mains cords run off the desk's rear edge.

## Inside (atarist_layout.py, atarist_inart.py, atarist_board.py, atarist_units.py, atarist_open.py)

S = `ebay-2026-12-22/atarist-osat/168792994499` (main board C070523-001 REV.D, "1887", with both shields: the board of a 1040STF without a television
socket, as the modelled machine), W = "Inside the Atari 1040ST", B. Edwards, PC World (pcworld.com/article/511497, pictures via web.archive.org),
F = info-coach.fr/atari/hardware/disassembly.php (STF), T = `.../atarist-osat/267336149303` (C103253 REV.3, an STFM: used only for the arms-on look of the
Shifter's box, never for places).

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Main board | outline, 57 two-row chips, 2 square sockets, headers, small parts, silk screen, leads | S 02 squared, S 03-06; scale 4.16 x 4.24 px/mm fitted to 22 rows of 2.54 mm pins; the case's sockets, cartridge slot and mouse bay then fall in place within 3 mm | SCALED |
| Tracks | bundles as they run on the photo, single tracks filled in | S 02 | bundles SCALED by eye, the rest ESTIMATE |
| Chip prints | as read on S; three small chips whose print is not legible are blank | S 02-06 | SCALED |
| GLUE, MMU, Shifter | absent in S; numbers C025915-38, C025912-38, C025914-38 | retrotechcollection.com, Atari 520ST; fitted chips W | numbers from text; which square socket holds which is INFERRED: the memory's address resistors run from U15 |
| Shifter's box | tin frame, lid with two spring slots | S 02, W | SCALED, height ESTIMATE |
| Upper and lower shield | outline, openings, step, slots, lugs | S 01 squared, S 02, T 02 | SCALED, heights ESTIMATE; insulating sheet under the board left out |
| Power supply | Mitsumi board, 127 x 85 mm, parts in place | F (power supply from above), W | SCALED by eye; underside ESTIMATE |
| Shield of the power supply | 9 x 8 holes, four cut corners, two tabs | S 01, W | SCALED, height ESTIMATE |
| Disk drive | black top with four pads, grey front | W; front from the closed model | SCALED; underside ESTIMATE, plain |
| Connector cover | C070543 with oval hole | S 01 | SCALED |
| Keyboard | light frame C070597-011, green board, HD6301V1, diodes, resistors, bracket with both sockets, lead with 8-way plug | W | SCALED by eye; tracks and the left half of its back ESTIMATE |
| Posts and screws | seven case screws, three drive screws; the drive's three black sleeves and one metal column stand on the board, which has only screw holes at the case's posts | closed model's holes, F (drive taken out), W (bare board) | places SCALED, heights ESTIMATE; the lid's posts standing on the board ESTIMATE |
| Order of work | nine steps | F, W | |
| Top case coming off | left side first, turning about the lower right edge, then off the drive's front and up | F ("lift the cover from the left") | angle of 10 degrees fitted to the model's own clearances |
| Electronics coming out | front edge raised 3 degrees, forward 8.5 mm out of the rear wall, then up | F (picture of the assembly held by its front edge) | distances fitted to the model |
| Notch in the tray's right wall | 104.7 mm wide, open upwards, where the drive's front stands | W (tray with the drive in it) | size from the drive, ESTIMATE |
| Hidden clearances | cheeks of the lid beside the groove, inside of its rear corners and of the port wall 1 mm thinner than in the closed model | none: hidden, needed for the two movements above | ESTIMATE |

Corrected 26 December 2026, small things: Contacts of the cartridge port gilt, as in sisar-stfm-liittimet-vasen-midi-moduuli-01.jpg and -viisto-02.jpg.
