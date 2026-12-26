# MGT SAM Coupé, its power supply and leads: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit of five photos (rms 1.6 px at 1000 px),
set by the published width; depth then comes out at 261.7 mm (published 260), and the joystick pins at 2.745 mm (standard 2.77).
ESTIMATE: no source gives it. The pictures were compared locally only; none is in the repository.
Folders: E = `ebay-2026-12-22/sam-coupe/`, O = `open-sources-2026-12-22/sam/`. The unit modelled is E 237154628735:
two drives, 512K; its own rear and underside. Sharper photos of the same parts on other units fill in detail.

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 438 x 261 x 81 mm over the keys | worldofsam.org, SAM Coupé specifications (438 x 260 x 81) | MEASURED |
| Wedge | 11 degrees, front edge 18 mm from the front, crest 78 mm high at 220 mm | camera fit of O nappaimisto-ylhaalta-1, E 198704512931/01, /03, /04, E 237154628735/05 | SCALED |
| Wall thickness | 2.5 mm plastic, 1.0 mm steel | none | ESTIMATE |
| Front strip | three parts, joints at 74.5 mm from the middle | O nappaimisto-ylhaalta-1; E 237154628735/14 | SCALED |
| Disk drives | two 3.5 inch fronts: bevelled recess, blue flap, thumb notch, grey lamp, blue eject key | E 237154628735/14 | SCALED |
| Lamps `lamp_fd0` (left, drive 1), `lamp_fd1` | square lens lower left, grey while off; lit while the drive works | place E 237154628735/14; order and meaning MGT, Sam Drive manual 1990 (worldofsam.org) | SCALED; lit green after an owner's remark on spectrumcomputing.co.uk, seen only as a search summary: ESTIMATE |
| Flaps `flap_fd0`, `flap_fd1` | shut without a disk; swing inwards on the upper edge, 82 degrees in 0.2 s | E 237154628735/14 (shut) | shut state SCALED; hinge, angle and time ESTIMATE |
| Behind each flap | black shaft 37 mm deep with floor, hub, rails and the arm for the shutter | the usual 3.5 inch drive | ESTIMATE; in the opened machine the works of `sam_open_drive.py` stand there |
| Eject keys | go in 1.6 mm; they throw the disk out and open nothing | Sam Drive manual | travel ESTIMATE |
| Feet | four, dark blue, half round, on the two flanks; hollow with a cross rib underneath | E 198704512931/01, /03; E 237154628735/10 | SCALED |
| Rear ledge | 30 grooves, pitch 13.9 mm, open for their front 20 mm | O nappaimisto-ylhaalta-1, kotelo-takaa-1 to -3 | SCALED; two neighbouring grooves with a bridge, the 13th and 14th from the left: E 237154628735/04 |
| Keyboard frame | raised lip 2 mm, opening 358 x 107 mm | O nappaimisto-ylhaalta-1; E 198704512931/18 | SCALED |
| Keys | 72, pitch 20.1 x 20.3 mm; L-shaped RETURN | O nappaimisto-ylhaalta-1 | SCALED; height of the caps 7.5 mm over the slope SCALED; tops hollowed about 1 mm from side to side (O kotelo-takaa-1, E 237154628735/08), tilt of the rows ESTIMATE |
| Legends | text, place, size; braces over F and G, a slanted stroke over 7 | O nappaimisto-ylhaalta-1; E 237154628735/01, /07 | SCALED |
| SAM coupé mark | 78.4 x 17 mm, blue and red | outline traced from O muu-logo-samcoupe-1, E 198704512931/07, E 237154628735/18 | SCALED |
| M.G.T mark | 39.5 mm wide, blue with three red points | O muu-logo-mgt-1 | SCALED |
| Name line under it | 33.6 mm wide, 0.11 of the height of the mark below it; the same lettering on the label underneath and on that of the supply | outline traced from E 237154628735/12 (its scratched R redrawn), spacing and place from O muu-logo-mgt-1 | SCALED |

## Rear, seen from behind left to right

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Port panel | black steel, set back 3 mm under a white lip | O kotelo-takaa-1 to -3 | SCALED |
| BREAK | round black button | O kotelo-takaa-1; E 237154628735/17 | SCALED |
| MIDI OUT, MIDI IN (NETWORK) | 7-pin DIN sockets | O kotelo-takaa-1; E 237154628735/17 | SCALED, pins counted |
| JOYSTICK | 9-pin D plug, 5 over 4 pins, black shroud | O kotelo-takaa-1; E 237154628735/17 | SCALED, pins counted |
| MOUSE | 8-pin DIN: seven round one | O kotelo-takaa-1; E 237154628735/17 | SCALED, pins counted |
| RESET | round red button | O kotelo-takaa-1, -2 | SCALED |
| EXPANSION CONNECTOR | DIN 41612 socket, three rows of 32, 2.54 mm pitch, cream; body 82.5 mm, opening 90.4 mm, scaled by the contact pitch and the grooves | O kotelo-takaa-2; E 237154628735/16 | SCALED, contacts counted |
| CASSETTE | 3.5 mm socket with metal ring | O kotelo-takaa-2; E 237154628735/15 | SCALED |
| LIGHT PEN/GUN, AUDIO OUT | 5-pin DIN, 180 degrees | E 237154628735/15, /16 | SCALED, pins counted |
| ON/OFF | black push button in a cut-out | O kotelo-takaa-3; E 237154628735/15 | SCALED |
| SCART | 21-way socket, 10 over 11, notch at the top | O kotelo-takaa-3; E 237154628735/15 | SCALED, contacts counted |
| POWER | 6-pin DIN: five round one | O kotelo-takaa-3; E 237154628735/15 | SCALED, pins counted |
| Labels | white, condensed bold | O kotelo-takaa-1 to -3 | SCALED |
| Places along the panel | read against the grooves of the ledge | the same photos | SCALED in all three photos, within 3 mm |

## Underside

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Steel tray | fold near the front edge | E 237154628735/10; E 198704512931/08 | SCALED |
| Vents | two fields of 23 slots, 41 mm long | E 237154628735/10; E 198704512931/08 | SCALED, counted |
| Dimples | eight, the rear four with screws | E 237154628735/10 | SCALED |
| Screws and holes | six bright screws, seven holes | E 237154628735/10 | SCALED |
| Label | 89 x 68 mm, turned a quarter; the number field is left empty | E 237154628735/12; E 198704512931/07 | SCALED |

## Inside

For `sam.open.glb` (`sam_layout.py`, `sam_layout_tracks.py`, `sam_inart.py`, `sam_open.py`, `sam_open_board.py`, `sam_open_drive.py`).
R = retrohax.net, "Sam Coupé refurb", photos of one machine taken apart; W = worldofsam.org, pages "Internal PCB", "Disassembly",
"Keyboard", "Drive issues", "Replacement parts". All pictures were compared locally only; boards and labels are drawn from the tables.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Main board | version 1.1, "SAM Coupé 1989", T-shaped, 418 x 146 mm in the model | W, scans of both sides of a bare board; R; E 178562050890/07 | SCALED |
| Scale of the board | drawn 4 % larger than the scan by its 2.54 mm pitch: so its sockets and seven screws meet the openings and holes of the closed model | the scan against the closed model, within 3 mm | SCALED |
| Tracks, pads, print | wide, straight and slanted tracks and the pads at their places; the fan beside the custom chip read by eye; some thin joins are missing | the scans | SCALED |
| Chips | Z80B (GoldStar Z8400B PS), custom chip in an 84-pin carrier (VLSI VGT7910-7058, SAM-COUPE-1B), 27C256 ROM, two TMS44C256, SAA1099P, MC1377P, one 6-pin opto coupler without its print | R; places from the scan | SCALED, print read from the photos |
| Name of the custom chip | the photo shows no "VGC 10023"; the print of the photo is used | R | SCALED |
| Resistors, diodes, capacitors, transistors | number and place from the print of the board; colours by group; bands not by value | the scan, R | SCALED, values ESTIMATE |
| Heights over the board, bodies of the sockets behind the panel | board top 15.2 mm over the desk | sockets of the closed model; shapes from R | ESTIMATE |
| Memory card, 256 KB | 38 x 45 mm, socket for 26 pins, two chips, one capacitor; goes in from below behind the label plate | E 178562050890/07; W, fitting instructions | SCALED; its tracks and underside ESTIMATE |
| Opening behind the label plate | 62 x 77 mm; bare back of the plate | R | SCALED |
| Holes for the case screws, bosses of the base, blue resistor network behind CON1, hoods of the DIN sockets | five holes and one in the rear panel, at the screws | R; E 178562050890/07, /08 | SCALED; slope of the hoods ESTIMATE |
| Screws and order of the work | drives first, two screws each; six case screws; lid, two keyboard tails; seven board screws | W, "Disassembly"; R | from the text |
| Lid from inside | keyboard well with four screw holes and a slot for the tails, screw posts with ribs, open grooves | E 178562050890/08; W | SCALED; depth of the well and thickness of the ribs ESTIMATE |
| Keyboard | black frame with white plungers, rubber mat with domes, green membrane, metal backing plate, tails of 8 and 9 ways | R; W, "Keyboard" | order and colours from the photos; domes and contacts at the keys of the model; tracks of the membrane, thickness and small screws ESTIMATE |
| Drive shell | two plastic halves with clips, 14 slots, faint outline on top | R | SCALED; inside, underside and rear opening ESTIMATE |
| Drive | Citizen U0DC-09A: flywheel, belt, idler, two motors, head carriage, upper plate with lever and springs, floor with cut-outs, bar code label without its number | R; W, "Drive issues" | SCALED by the 101.6 mm width, from photos laid out flat (upper side, small board, underside); holes, bracket, lever, slits, cans and sockets at their places; heights and the tiny chip parts ESTIMATE |
| Controller card | VL1772-02PC in a socket, SN74LS04N, a second 14-pin chip whose print cannot be read (left blank), 32-pin plug and 26-pin socket underneath | R | SCALED; tracks ESTIMATE |
| Disk drive 2 | the same shell and card, a plain steel box inside: it stays closed | none | left out |
| Loops of the keyboard tails | free | none | ESTIMATE |

## Power supply and leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Power supply | 147.5 x 170 x 56.5 mm: light grey cover 45.5 mm, black toothed base 11 mm | camera fit of E 198704512931/16, where it stands beside the computer | SCALED, about 4 %; the base within about 2 mm |
| Colour of its cover | light grey, about 0.87 of the brightness of the computer | E 198704512931/16 | SCALED |
| Vents | 14 slots a side, 19 in front, 19 behind, running over the edges | E 237154628735/18, /19 | SCALED, counted |
| Label on top | 134 x 26 mm, double frame, SAM coupé, Power Supply Unit | E 237154628735/18 | SCALED |
| Black underside | slots, sunk screws, pads, cover plate with its groove, round recess with a slot, M.G.T label with white points | E 237154628735/20; E 178562050890/12 | SCALED |
| Rear: grip of the mains lead and two more leads | places from left to right | E 237154628735/18, /20; E 178562050890/11, /12 | SCALED; heights ESTIMATE. PENDING: request 184 |
| How it connects to a television | one lead with a 6-pin DIN plug from the supply to POWER carries 5 V, 12 V and, back, picture and sound; the modulator in the supply feeds the aerial socket | print on the supply "POWER SUPPLY/TV MODULATOR" E 237154628735/20; user's guide by Mel Croucher, setting up; worldofsam.org | documented |
| DIN plug at POWER | moulded, ribbed relief | E 198704512931/16 | SCALED; detail PENDING: request 185 |
| Aerial lead | phono plug at the supply, coaxial plug at the set | user's guide (text); the lead in its box E 198704512931/13 | plug shapes PENDING: request 185 |
| Runs of the leads | free | none | ESTIMATE |
| Drive units behind the fronts | in the closed model each front has the black shaft of its disk behind it; the drives themselves are in the open version | see "Inside" | SCALED |
| Second plug hanging behind the television | the loop aerial lead of the set itself, unplugged while the computer is connected | `tv_fidelity14.py` | see its table |

## Television

Fidelity 14 inch colour portable, `tv_fidelity14.py`; its table is in `spectrum.sources.md`. It has the lamp of the chosen programme (`lamp_monitor`).
