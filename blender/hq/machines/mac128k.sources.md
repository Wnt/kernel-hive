# Macintosh 128K: picture tube and checked sizes

Method: the edges of the picture and of the bezel's opening were traced to a fraction of a pixel in each photo and a camera
plus a curved face were fitted to them together. Seller photos and video frames are private references, named here by path only.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Tube type | 9 in monochrome, curved both ways | `ebay-2026-12-22/macintosh-128k/287770267098/03.webp`, `298645026114/05.webp`: all four edges of the glass bow | photo |
| Radius of the glass | 500 mm both ways (was 793 mm) | oblique lit photo `840206667529/04.webp`, camera 21 degrees above and 54 aside: top and bottom edge of the picture fit 550 to 650 mm, with 800 mm possible. The phosphor is seen through thick glass and looks flatter than the outer face, for which 380 mm is the usual figure for 9 in tubes | ESTIMATE between the two |
| Depth of the middle of the glass | 10 mm behind the bezel's face, black gap widest at the corners | `287770267098/03.webp` | ESTIMATE |
| Picture | 174 x 116.2 mm (512 x 342 square pixels), corners rounded 3 mm | share of the opening in `287770267098/03.webp` and `298645026114/05.webp` | SCALED; the size in mm is an ESTIMATE |
| Unlit phosphor | #2e312f | lit units without flash: #2a2b2b in `298645026114/05.webp`, #28292c in `840206667529/04.webp` | SCALED |
| Computer | 345 x 244 x 276 mm (H x W x D) | Apple owner's guide 030-0687-B, page 150 (`open-sources-2026-12-22/mac128/mitat-omistajan-opas-s150.jpg`): 344 x 246 x 276 mm | MEASURED, within 1 % |
| Side profile | the front frame leans back 6.5 degrees, the back is upright, the foot is 243 mm deep; frame's lower edge 56 mm up, seam 17 mm behind the face, chamfer from (249, 325) to (276, 279) | `mac128-muut-lahteet-2026-12-22/sisar-512k-kotelo-sivu-1.jpg` and `-2.jpg`, left and right flank: 13 points and one camera each solved together, 0.6 px left over; the depth is held at the owner's guide's 276 mm. The model's edges drawn over both photos lie on the seam, slots and outline | SCALED, about 2 mm |
| Places on the back | badge, plates, battery door, switch, inlet, lock slot, screws, sockets | `H9dxJ7uNXOA` 4:55 and `sisar-512k-kotelo-takaa.jpg` flattened with a fitted camera each | SCALED; the two agree within 1 mm |
| Places on the front | screen opening 204 x 157 mm, disk slot, logo | `137845815473/01.webp`, `sisar-512k-kotelo-edesta.jpg`, flattened to the 244 x 290 mm frame | SCALED, about 2 mm |
| Top | 44 slots a side at 3.94 mm, grip 142 to 172 mm behind the front | `298645026114/15.webp`, flattened | SCALED, about 2 mm; a Macintosh Plus, same moulding |
| Keyboard | 336 x 146 mm, 64 mm high | same page: 336 x 146 x 65 mm | MEASURED |
| Mouse | 62 x 97 mm body, 37 mm high (was 33) | height from the same page; its 109 mm length is taken to include the cord's strain relief; body from Museums Victoria | MEASURED; what the 109 mm covers is an inference |
| Rear sockets, left to right from behind | mouse DE-9, drive DB-19, printer DE-9, modem DE-9, sound | `open-sources-2026-12-22/mac128/liittimet-takaa-unaltered.jpg` | photo, order agrees |
| Right edge of the back, top to bottom | battery door, switch, mains inlet | same photo | photo, order agrees |

## Lamps and parts that open

None, and the model has no `controls`. No lamp on the front, on the drive or on the M0110 keyboard: `sisar-512k-kotelo-edesta.jpg` (machine on), `nappaimisto-m0110-paalta.jpg`.
The disk slot is simply open, 43 mm deep with dark walls, and has no flap or eject button on the front: the machine puts the diskette out by itself, the 1.7 mm hole is for a paper clip.

## Insides (`mac128k.open.glb`)

Built by `mac128k_inside.py` (parts, steps), `mac128k_chassis.py`, `mac128k_boards.py`, `mac128k_layout.py` (tables), `mac128k_board_art.py` and `mac128k_inside_art.py`.
**V** = stills of four repair videos of this model (private references, looked at and measured, never used as a texture).

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Steps 1-4 | cords, rear case, logic board, analog board | V ZoetLdcn69E, H9dxJ7uNXOA | seen; distances ESTIMATE |
| Steps 5-8 | insulating card, chassis, drive, tube | V ZoetLdcn69E, _OHPGy6Nu0 | seen loose; order partly ESTIMATE |
| Logic board | 221 x 221 mm; chips, resistors, capacitors, connectors by name | V _OHPGy6Nu0 25:30 from straight above, scaled on the 2.54 mm pitch of the 68000; margins from ZoetLdcn69E 2:10 | SCALED, about 1 mm; tracks and small resistors by eye |
| Logic board, place in the case | full length, front edge 44 mm behind the face of the machine | sockets come out through the back | SCALED from the sockets. Until 23 December 2026 the board was shortened by 9 %: the closed case had an upright front, a leaning back and a foot 33 mm too shallow |
| Analog board | 281 mm along the front, 186 mm at the top, 246 mm at the bottom, square to the leaning front; large parts | outline from `298645026114/21.webp` (Macintosh Plus, same board outline) flattened by the measured profile; parts V _OHPGy6Nu0 26:15, H9dxJ7uNXOA 7:00 | outline SCALED, about 3 mm; places about 5 mm, heights by eye: ESTIMATE; small parts filled in |
| Insulating card | white, notched outline, a hole over each of the five adjusters, red triangle, seven holes over the loudspeaker | layout V H9dxJ7uNXOA 7:35; places and words read off the Macintosh Plus card in `298645026114/21.webp`, without its configuration box | SCALED on the sister machine; the Japanese and Chinese lines are left out |
| Chassis | shelf with windows, flanks beside the logic board, rear edge with five holes, drive's hood; square to the leaning front like the drive and the tube | flank, its holes and slots from `298645026114/21.webp`; V H9dxJ7uNXOA 6:55, 7:00, 8:15, TiJTBwFGgXs 8:50 | flank SCALED; windows and rear edge by eye, about 5 mm |
| Disk drive | Sony OA-D34V, 400 KB | V _OHPGy6Nu0 8:45-9:25, 21:30 | large parts seen, sizes ESTIMATE |
| Picture tube | Samsung 9-inch, yoke, braid, labels | V H9dxJ7uNXOA 7:00, TiJTBwFGgXs 9:00 | outline by eye, length ESTIMATE; serial number left out |
| Harness, leads, ribbon | routes and colours; the ferrite sleeve hangs beside the tall capacitors, 58 mm left of the middle (place ESTIMATE) | V H9dxJ7uNXOA 7:00 | by eye |
| Inside of the rear case | plain walls | V gfLpYNmaSHA 0:00 | wall thickness ESTIMATE; the moulded signatures are not modelled |

Corrected 26 December 2026, small things: Bed of the front badge has rounded corners, radius 1.6 mm, SCALED from photo 137845815473/01.
