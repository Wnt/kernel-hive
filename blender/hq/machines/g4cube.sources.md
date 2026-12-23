# Apple Power Mac G4 Cube (M7886, 2000, 450 MHz): sources

Photos under `ref/` (C03 = "Apple Power Mac G4 Cube - Product Shot", same author and licence as C): C = Wikimedia Commons "Apple Power Mac G4 Cube - Base / Connectors" by Binarysequence, CC BY-SA 4.0; K, B, H =
`muut-lahteet-2026-12-22/g4cube/` kardasz-*, mcbx-*, moth-* (local comparison only). GUIDE = Apple, "About the Power Mac G4 Cube" (user guide);
SERVICE = Apple Service Source, Power Mac G4 Cube; SD15 = Apple Service Source, Apple Studio Display (15-inch ADC).
Plan positions of the underside come from the 7.0 mm hole lattice, solved by homography from K rear-io and C Connectors.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cube, outer size | 195 x 195 x 248 mm | Apple, support.apple.com/en-ge/112466 | MEASURED |
| Lift | the core slides out downwards without touching the sleeve; checked every 10 mm over 260 mm | - | CHECKED |
| Core box behind the acrylic | 176.6 mm square, from 57 to 239 mm above the desk | B 014 (straight front), H 1697, B 003 | SCALED |
| Acrylic sleeve | wall 9 mm round the box, thinning to 5 mm at the foot; vertical corners r 17 | K rear-io, C Base, B 002 | SCALED |
| Cable opening at the rear foot | wide U, 132 mm at the desk, 100 mm at the top, 52 mm high | K rear-io, C Base, B 004 | SCALED |
| Disc slot | front, 147 x 13 mm opening narrowing to 122 x 4.5 mm | H 1697, B 003 | SCALED |
| Raised silver top | drawn at z 244.0; the real sheet top is at 238.6 mm. DELIBERATE STAND-IN for refraction, which lifts it for the eye and which an ordinary clear material lacks; from about 60 degrees above. The sides of the box end at the real 238.6. The opening version should use the real height for its metal | compared with K front, C03, B 003, H 4826 | STAND-IN |
| Look of the clear parts | strips of light and dark at corners, top edge and foot, drawn in `g4cube_glass.py` with colour and alpha; own drawing, no photo in it | K front, K top-vent, C03, B 001, B 014, H 4826, H 4884; display frame SD15 photos; speakers K desk-setup | SCALED, drawn |
| Rear air slot | 144 x 15 mm; the metal has three rows of 3.2 mm holes at 4.3 mm, 31 in a full row. Through the acrylic one sees the rear row, a sliver of the second and mirrored light, and this is what is drawn | H 1697, H 1764, H 1771, B 003, K top-vent | SCALED |
| Main vent | stadium 121.6 x 63 mm, 3 mm rim, 13 blades 8 mm apart | H 1697, H 1712, B 003 | SCALED |
| Top fasteners | two turned steel discs, 10 mm, 75 mm from the middle; their necks are not seen through the slab and are left out | H 1699, B 003, C03 | SCALED |
| Power button | printed symbol 6.8 mm, 51 mm behind the middle, over a round sensor | B 003, H 1697, SERVICE (gasket) | SCALED |
| Front apple | slate, 44 x 57 mm, raised | B 014, B 002, K front | SCALED |
| Rear print | apple, name, approvals; the last figure of the CSA number cannot be read and is left out; it stands on the acrylic and throws a shadow on the box | B 004, C Base | SCALED, drawn |
| Bottom plate | 172.5 mm square, corner r 9, painted silver | K rear-io, C Connectors | SCALED |
| Perforation | 3.5 mm holes, staggered 3.5 mm steps; 400 in the front field | K rear-io, C Connectors (counted) | SCALED |
| Handle | bar 148 x 27 mm in a 150 x 42 mm recess, two legs, lock slot 13.5 x 9 mm | K rear-io, C Base, B 006 | SCALED, leg depth ESTIMATE |
| Ethernet | RJ-45 in a 21.5 x 17.7 mm slate blue translucent frame | C Base, C Connectors | SCALED |
| FireWire | two 6-pin sockets, 11 mm apart, one 24 x 24.4 mm frame | C Base, C Connectors | SCALED |
| USB | two type A sockets, 19.5 mm apart, one 38.3 x 11 mm frame | C Base, C Connectors | SCALED |
| Modem | 16 x 18 mm frame, black body, four contacts | C Base, C Connectors | SCALED |
| Power inlet | 17.3 mm ring, steel sleeve, four contacts | K rear-io, C Connectors | SCALED |
| Reset and programmer's buttons | 9.6 mm dark rings with a pale lens, 10.7 mm apart | C Base, C Connectors | SCALED |
| Graphics card | ADC with two spring clips, DE-15 with two posts, monitor icon, "Rated 28V DC 4A Max" | C Base, K rear-io | SCALED |
| Icon strip | 136 x 6.4 mm, seven icons | C Base, C Connectors | SCALED, drawn |
| Configuration label | 135 x 7.1 mm, neutral bar codes, no numbers | K rear-io, C Connectors | SCALED, drawn |
| Power adapter | stadium section 112 x 38 mm, 165 mm long, two perforated fields, recessed ends | K desk-setup, H 4884, GUIDE p. 7-8 | shape SCALED, size ESTIMATE (request 350) |
| Speakers | clear ball 92 mm, driver with three wire rings, axis tilted up 18 degrees | H 4880, H 4884, K desk-setup, B 016 | SCALED (request 351) |
| Digital amplifier | black core in a clear case, 36 x 62 x 16 mm, headphone socket in front | K desk-setup, GUIDE p. 20 | SCALED (request 351) |
| Display, outer size | 409 x 401 x 170 mm; 15.0 inch panel | Apple, support.apple.com/en-lb/112470 | MEASURED |
| Display, front | clear easel frame with two feet, pinstriped bezel, apple, two touch switches | GUIDE p. 20, SD15 photos | SCALED |
| Display, rear | three perforated strips, two USB ports, hinge, clear foot, cable grommet, four round screws; the small print is grey lines, as no photo shows its words | SD15 photos and exploded view | SCALED, tilt 12 degrees ESTIMATE |
| Plug of the display lead, DC plug | moulded hoods | GUIDE p. 7-8, 22 (drawings) | shape and size ESTIMATE, PENDING: requests 350, 352 |
| Mark of the programmer's button | chevron in a ring | K rear-io (close crop) | SCALED |
| Heat sink under the vent | fins at 8 mm with fine cross wires | B 003, B 006 | pitch SCALED, height ESTIMATE |
| Depth of the sockets | 5 to 7 mm | - | ESTIMATE |
| Keyboard, mouse | the museum's Pro Keyboard and Pro Mouse | `apple_pro_input.py` | as there |

The museum shows the 15-inch Studio Display with the Apple Display Connector: Apple's own user guide pairs it with the Cube, and its service
manual shows it from every side.

## Insides (`g4cube.open.glb`)

Built by `g4cube_inside.py` (parts, steps), `g4cube_boards.py`, `g4cube_units.py`, `g4cube_layout.py` (tables), `g4cube_board_art.py` and `g4cube_inside_art.py`.
"C" are the photos of a bare core on Wikimedia Commons (Binarysequence, CC BY-SA 4.0), each straightened on the four corners of the frame; SERVICE is
Apple's service manual. A film of the same work was looked at beside them. All were measured, never used as a texture.

| item | modelled | source | how |
|---|---|---|---|
| Order of the steps | graphics card, modem, memory, converter, top plate, disk, logic board, wireless door, drive, heat sink | SERVICE | seen; Apple takes the disk before the top plate; ways and distances ESTIMATE |
| Logic board | 167 x 149 mm, face 46.5 mm behind the middle; "820-1100-A" | C Main PCB, Main PCB 2, straightened from two sides | SCALED, the two agree within 1 mm |
| Logic board, chips and sockets | every tall part at its own place, wording as read | the same | SCALED, about 1 mm |
| Small parts and tracks of all boards | rows and bundles of the same density | by eye | ESTIMATE |
| Graphics card | 82.6 x 147 mm, 11 x 11 pin heat sink, eight memory chips, "109-72700-01"; the green clip is part of the machine | C Video card; SERVICE p. 40-41 | SCALED |
| Riser | 141 x 39 mm, beside the memory | C Video card, Hard drive | SCALED; its rear ESTIMATE |
| Memory | three 168-pin modules | C Hard drive, Video card; the standard for the size | place SCALED |
| Modem | 54.4 x 55.6 mm in a black sheet with approvals | C Modem card | SCALED; wording redrawn, no numbers |
| DC-to-DC board | 37 x 144 mm on edge, chokes and cans towards the middle | C Wifi module slot, Video card, Main PCB | outside SCALED, inner side SCALED to about 2 mm |
| Processor board, heat spreaders | under the logic board, 98 x 112 mm | SERVICE p. 77 | seen; size and parts ESTIMATE |
| Ethernet card | edge only is seen in the photos | C Hard drive | place SCALED, face ESTIMATE |
| Columns, aerials, door, strap, drive cage | steel channels, two holes, white plates 27 x 38 mm, three-armed pad | C Hard drive, Wifi module slot | SCALED, about 1 mm; depth ESTIMATE |
| Hard disk | 3.5-inch disk on its long side behind the drive | C Hard drive; form factor | place SCALED; sockets ESTIMATE; no numbers |
| Lithium cell | Saft LS 14250 | C Hard drive | SCALED |
| Heat sink | 15 fins at 8 mm, in two halves; three captive screws in the front one | C Touch button, SERVICE | pitch SCALED, height ESTIMATE |
| Top plate | opening 126 x 90 mm with a tongue and the collar of the button | photo of the loose plate, straightened on its corners | SCALED, about 1 mm |
| Power button board | black board with two screws and a white switch | C Touch button and film | seen; size ESTIMATE |
| Optical drive, front panel | upright slot-loading drive behind a plain sheet with one pressed field | SERVICE, film | place SCALED; label wording ESTIMATE |
| Inside of the sleeve | black mesh behind the vent, collar of the button, two white pads | film | seen; size ESTIMATE |
