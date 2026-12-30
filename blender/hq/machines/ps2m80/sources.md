# IBM Personal System/2 Model 80, type 8580-071: what was modelled from what

Machine: IBM 8580-071 of the first series (1987): 80386 at 16 MHz, 2 MB, 70 MB ESDI disk, red power switch, two 1.44 MB diskette drives.

Sources (`R/` = `ref-ps2m80/`, `K/` = the pictures in `muut/kuvat/ps2m80/`; both stay outside the repo and are for comparison only)

- KA: `K/ka071-1` to `-10.jpg`, one real 8580-071 from all sides; its label reads "TYPE 8580-071". Main source of the outside. Cameras of nine pictures solved together from the corners of the case.
- RN: `K/retronn-8580innen.jpg`, a 16 MHz 8580 open, photographed square to its left side; `K/retronn-8580_esdi.jpg` and `K/retronn-8580_1mbram.jpg`, its disk adapter and memory card, square on.
- K2: `K/ka8580-1` to `-7.jpg`, a second open 8580 at a slant.
- UL: `K/userlandia-model80*.jpg`, a later 8580-081: shape and lit power lamp only.
- GU: `K/gunkies-ps2-80.jpg`, a Model 80 running OS/2.
- PAT: US design patent D293,909, IBM, 1988: six sides, `R/sivut/patent-*.jpg`.
- TR: IBM Technical Reference for the Model 80, `R/ibmfiles-model80tr.pdf`.
- HMM: IBM PS/2 Hardware Maintenance Manual, October 1994, printed pages 207 (board) and 251 (exploded view).
- BR: IBM brochures G580-0795-01 and G580-0798-01, 1987. ARD: opening drawings, `K/ardent-*.gif`.

MEASURED = a document gives the number. SCALED = read off a picture with a solved camera or a known size in it. SEEN = shape or colour from a picture, size judged. ESTIMATE = judged.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 597 x 165 x 483 mm on its feet; feet 318 mm wide | TR figure 1-8 (BR: 597 x 166 x 482) | MEASURED |
| Height of the feet | 12 mm, case 585 mm | KA-1, KA-7, PAT | SCALED |
| Front panel | 22 mm deep, recess 127 x 404 mm, floor of the recess 12.1 mm in, hoods 2.3 mm in | KA-1, KA-2, solved together | SCALED |
| Units of the front | joints at 552, 492.8, 433.3, 372.2, 362.5 and 202.4 mm above the underside | KA-1, KA-2; PAT agrees | SCALED |
| Slots | front 2 x 21, right side 2 x 64 at the top, left side four such rows | KA-1, KA-4, KA-6, counted | SCALED |
| Badge | oval 35.3 x 25.9 mm, dark violet grey, "IBM" with the lines "Personal System/2" and "Model 80" set right | KA-3 | SCALED |
| Type label | "TYPE 8580-071" | KA-2 | SEEN; the serial number below it is left out |
| Switch block | sun and disk signs, I and O, red paddle in a recess, its lip hanging past the lower edge of the block | KA-2, KA-5, KA-10, GU | SCALED |
| Diskette fronts | slot, finger hollow, lamp window, blue button "1.44" | KA-2 | SCALED; the 41 mm chute behind the lip ESTIMATE |
| Second diskette drive | present; IBM delivered one, the second was an option | KA; BR lists a second one among the options | SEEN |
| Left cover | joint 19.5 mm from the side, round lock with two signs, two coin screws, finger recess, notch at the rear | KA-6, UL | SCALED |
| Handle | grip 19 mm wide with two arms, folded into the top; axis 77 mm from the right side | KA-5, PAT | SCALED; thickness 14 mm ESTIMATE |
| Feet | T-shaped, 56 mm deep, thinner towards the ends | PAT, UL | SCALED; pads under them ESTIMATE |
| Rear, upper | recess of the supply, inlet on its side, 3 x 10 slots, plug of the foot storage, screw | KA-7, KA-8 | SCALED; depth of the recess ESTIMATE |
| Connectors | from the top: keyboard, mouse, parallel, serial (pins), display | KA-8; names HMM page 207, numbers 14 to 10 | SCALED |
| Label fields | type plate, field with a key slot, approval of the German post office | KA-8 | SEEN; numbers of the single machine left out |
| Card slots | eight, 21.25 mm apart, plated covers, black thumbscrews, 8 at the top | KA-9 | SCALED |
| Bar-code label under the slots | left out: it holds the serial number | KA-7 | - |
| Colours | the pearl of the museum's other PS/2 machines; frame rust red | KA, RN, K2 | SEEN |

## Display, keyboard and mouse

Units of their own beside the machine, listed under `with` in `spec.json`: `table_ps2m80`, `mon_ps2m80` (display and its lead) and `set_ps2m80` (keyboard, mouse, their leads).
The display can be exchanged alone. It is the IBM 8514 with its 8514/A card: `mon_ps2m80/sources.md`.

What IBM's brochures of 1987 say of the 8514 with the Model 80:

- G580-0798-01 (August 1987), "Supported displays": the colour displays 8512, 8513 and 8514 and the monochrome display 8503. G580-0795-01 has the same list and speaks of four analog displays with a choice in price and performance.
- Both give display modes for the built-in VGA only: 320 x 200 in 256 colours, 640 x 480 in 16 colours and text. Neither names 1024 x 768 or the 8514/A adapter, and their option lists do not hold that adapter.
- G580-0795-01 pictures the tower with a small colour display and a Model M; the display is not named there.

From other papers: HMM lists the "8514 16-Inch Color Display" and the "Display Adapter 8514/A" as a Micro Channel card, and gives 1024 x 768 at 43.5 Hz interlaced to the 8514 but not to the 8513.
So 1024 x 768 needs the 8514 (or a later display of that list) and an 8514/A card in a slot. The lead of the display goes to the card, and the bottom socket of the connector strip stays empty.
BYTE of June 1987 photographed the Model 80 with the 8514. IBM sold the card as an option: the machine is shown with it, not as the bare -071.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Slot of the 8514/A card | 6 | the card has contacts for the video extension, which only slot 6 has on this board; RN shows a two-board card with blue sockets in slot 6 | READ |
| Bracket | plate as on the other slots, HD-15 socket lying flat, 59 mm from the contacts | `K/retronn-8514a.jpg`, 7.53 pixels a millimetre | place along the slot SCALED; height in the slot and the plain plate ESTIMATE |

## Lamps and parts that open

| Item | Modelled | Source | Status |
|---|---|---|---|
| `lamp_power` | upper lens, sun sign; green: the supply runs | UL, lit; TR page 1-12 (one lamp) | READ |
| `lamp_hd` | lower lens, cylinder sign; amber: the disk is in use | GU, lit; sign KA-10 | READ |
| `lamp_fd0`, `lamp_fd1` | lens in the upper left of each diskette front; the drive is in use | KA-2, KA-10, dark | place READ; colour lit ESTIMATE, the green of the `ps2m77` |
| `button_fd0`, `button_fd1` | blue eject buttons, "1.44" rides with them | KA-2, KA-10 | READ; travel 3 mm ESTIMATE |
| `lever_power` | red paddle, shown on, tips to off | KA-5, KA-10, GU | READ; 17 degrees and speed ESTIMATE |
| `lever_handle` | carrying handle, turns up | KA-5, PAT figure 7 | READ; 90 degrees SCALED by eye |

The left cover with its lock and coin screws, the front panel and its clip-in fronts come off in the openable version. The lamps of the display and the keyboard belong to `mon_ps2m80` and `set_ps2m80`.

## Inside

The openable version (`open.py`) follows the order of LAHTEET.md, which is drawn from ARD and HMM: cover, speaker unit, front panel, leads, diskette drives, disk, cards, supports, supply, system board.
Depths and heights come from RN at 3.47 pixels a millimetre in the plane of the open side; parts deeper in the case come out a little too small there and were set by neighbours of known size.
No picture shows the machine from above when open, so places from left to right (x) are ESTIMATE throughout.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Front frame | cream above, rust red round the drives, grille of square windows below | KA-10, K2-7 | SCALED above, count of the windows and thickness ESTIMATE |
| Speaker and battery unit | speaker to the front, battery in a holder, red-brown plate; one twisted lead to the board | RN, K2-7, HMM item 6 | SCALED; battery without its brand |
| Power supply | block with a lower front part, perforated upper half, pull strap, DANGER and rating labels, fan with a wire guard in the floor, plugs P1 and P3 | RN, K2-4, K2-6 | SCALED; far side ESTIMATE. Rating: 225 W and the voltages as read in RN, without week and stamps |
| Switch block on the supply | leaves with it | HMM item 14 | DRAWING |
| Diskette support | box with four windows in the side, slanted openings in the top, white snaps, four screws | RN, ARD, HMM item 12 | SCALED |
| Diskette drives | golden bar above, silver lip below, button | KA-10 | SEEN; everything behind the front ESTIMATE |
| 70 MB disk | black lid with a round front end, 196 mm deep, in the rear place | RN | SCALED; chassis, board and sockets ESTIMATE |
| Front disk place | empty | RN has a 5.25-inch diskette drive there, an addition | our choice |
| Disk support, clamps | two bridges with four round blue knobs of six hollows | RN, K2-3, HMM item 7 | knobs and bridges SCALED; plate behind ESTIMATE |
| System board | connectors, slots J1 to J8, memory sockets, 386, empty socket for the 387, controller chips | RN, K2-5, K2-6; HMM page 207 and `K/ibmfiles-model_80_old_board.png` | SCALED where RN shows it; the part behind the disk DRAWING, its small chips ESTIMATE |
| Slots 1, 2, 4 with 32 bits, 6 with the video extension | contact strips 120, 77 and 109 mm | RN, K2-5, `model_80_old_board.png`; slot 6 lengthened to the contacts of the 8514/A card | SCALED |
| Disk adapter in slot 8 | "ESDI HARD DISK ATTACHMENT", 292 x 88 mm, blue handles | RN's square photo, 4.71 pixels a millimetre | SCALED; its bar-code number left blank |
| Display adapter 8514/A in slot 6 | board of 292 x 88 mm with 26 chips, two metal cans, two oscillators and four rows of contacts; memory board of 275 x 82 mm upside down over it on four blue sockets | `K/retronn-8514a.jpg`, square to both boards | SCALED; distance of 11 mm between the boards SCALED from RN; handles as on the disk adapter; labels with numbers left out |
| Memory cards | two of 1 MB, twelve metal-capped chips each | RN's square photo | SCALED. BR: 2 MB for the -071 |
| Leads | disk ribbons, diskette ribbon, disk power lead, ten leads to the board | RN, K2-6, HMM items 16 to 20 | kind SEEN; routes, folds and the colours' order ESTIMATE |
| Tracks on the boards | drawn, not copied | - | ESTIMATE |
| Movements | our own; each part leaves by the open side or the front | ARD for the cover, drives and support | ESTIMATE |

Left out: the other option cards and the 5.25-inch drive of RN, warning papers on the inner wall, stickers with dates.
