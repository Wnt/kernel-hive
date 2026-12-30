# ICL TeamServer Hi: sources

The "Intel H-series System Cabinet" of 1994-95 (ICL's name for it in DRS/NX 7), a floor-standing server, with ICL's colours of 1994.
Few sources exist. MEASURED = a document gives the number. SCALED = read off a photo or drawing. ESTIMATE = judged; no source shows it.

**The three sources that carry the model**
1. Two photos of the closed cabinet, front and left side, in the brochure "Fujitsu Servers for Unix" (Fujitsu ICL Computers, March 1997, page 2; classic.technology). By then the cabinet was lilac and black, with a Fujitsu badge.
2. ICL's icons of the same cabinet, 19 August 1994, in the system the museum runs (`/opt/observer/pixmaps`): colours, the door's three positions, the key switch's signs.
3. ICL's drawing of the cabinet for its monitoring program obServer, 10 August 1994 (`/opt/observer/observer.def`, record `hi_sys`): name, place and size of every unit in a front and a right view.

Scale: obServer's units have no measure in millimetres. The main board in it is 305 mm deep and 355 mm tall in TH99's drawing of the TeamServer Hi board; that and the 3.5-inch drives give 2.317 mm a unit. Both photo cameras were solved with that scale.
The whole cabinet may still be some 3 % larger or smaller.

| Item | What is modelled | Source | Kind |
|---|---|---|---|
| Body | 290 wide, 668 deep, 770 mm high over all with the floor plate and castors | photos and obServer | SCALED |
| Door | 268 mm wide, arched top edge highest right of the middle, slightly bowed, bright half-round bar across it | photos | SCALED |
| Colours | cream door, top cover and floor plate; mid-grey body; grey bar; dark badge | icons of 1994 (16 colours); the exact shades are judged | hues DOCUMENTED, shades ESTIMATE |
| Badge | dark plate 41 x 44 mm at the photographed place; on it the plain iCL mark of 1988 | place and size photos; the icon shows a black square there; what stood on it in 1994 is not shown anywhere | SCALED; its print ESTIMATE |
| Lower front | square holes in 13 rows that thin out downwards, every hole at its photographed place; lens-shaped finger grip on the right edge | photos | SCALED |
| Plinth | perforated front and left side with square holes | photos | SCALED; right side and rear ESTIMATE |
| Dark backing | behind the holes of the lower front and the plinth | they look black in one photo; in the other, light shines through the plinth | ESTIMATE |
| Floor plate | bowed in front, swept up at the rear over castors | photos (one castor visible) | SCALED; the right half mirrored; front glides ESTIMATE |
| Side panel | flat, six small fastener marks | photo of the left side | SCALED; right side mirrored |
| Top cover | three pieces with two joints | photo of its left edge | SCALED; upper face continues the door's arch, ESTIMATE |
| Panel behind the door | cream, three exchangeable-media bays one above the other at the upper left, key switch, service and reset buttons | obServer: order and places. How they look: ESTIMATE |
| Key switch | three positions with ICL's signs for off, standby and normal | icons of 1994 | signs DOCUMENTED, lock ESTIMATE |
| CD-ROM, quarter-inch tape, 3.5-inch diskette | plain drives of the period without makers' names; which drive sits in which bay | obServer names only "exchangeable media 1 to 3" | ESTIMATE |
| Rear | plain plate, exhaust grille at the top, one opening for all leads, mains socket and switch in the plinth | obServer puts a fan at the top rear and the supply in the plinth; the board's sockets look upwards inside the cabinet, so the leads must leave through an opening | ESTIMATE |

No labels were invented: the rear and the drives carry none.

## Lamps and parts that open

| Control | What it does | Source |
|---|---|---|
| door_front | slides 300 mm straight down in front of the lower half | icon `doordown`; distance SCALED from the icon |
| tray_cd, flap_fd0 | tray 122 mm out; flap inwards | ESTIMATE (usual drives) |
| lamp_cd, lamp_tape (green), lamp_fd0 (amber) | drive lamps | ESTIMATE |
| button_cd, button_tape, button_fd0, button_service, button_reset | press | places of service and reset from obServer; the rest ESTIMATE |

The cabinet has no power lamp or display: no source shows one.
In the case version the door slides down and swings to the left, as in the icon `dooropen`.

## Inside

No photo of the inside was found. Two kinds of drawings carry it: ICL's obServer drawing (which units there are, their places and outlines) and TH99's line drawings of the TeamServer Hi main board, memory card and H180i CPU card (sockets, headers, jumpers with their names). Board revision: the one TH99 draws; no part number is known.

| Item | Source | Kind |
|---|---|---|
| Twelve disk places, three rows of four, disks on edge; backplane behind them | obServer | SCALED; the column pitch is stretched to the real width. Four fitted disks, their frames and the open sheet cage: ESTIMATE |
| Control board beside the disks | obServer calls it CCS, and gives place and size | SCALED; everything on it ESTIMATE |
| Main board upright, sockets upwards, slots towards the front | obServer (order of slots, memory, processor); TH99 (305 x 355 mm) | SCALED |
| Eight EISA slots, SL1, SL2, SIMM banks 0 and 1, CN1, CN3 to CN8, J1, jumpers E0190 to E0807, two power sockets | TH99 | SCALED, names DOCUMENTED |
| Chips, capacitors, battery, tracks | - | ESTIMATE: plain chips without print; the tracks are random |
| Memory card: eight sockets, banks 2 to 5, four filled | TH99 | sockets SCALED; filling ESTIMATE |
| Processor card with lever socket at one end | TH99 | SCALED; heat sink and other chips ESTIMATE. The kind of processor is not stated |
| Graphics card and disk controller card | - | ESTIMATE: the main board has a VGA feature header but no VGA or SCSI socket, so both must have been cards; slots and looks assumed |
| Two fans: one upright high at the wall behind the drives, one lying on the shelf | obServer | places and size SCALED, looks ESTIMATE |
| Power supply in the foot | obServer | height and size SCALED; moved 60 mm forward of its drawn place, because the floor plate rises there; width and looks ESTIMATE |
| Wall, shelf, floor over the supply | lines in obServer's right view | places SCALED, holes ESTIMATE |
| Posts, rails, drive shelf, board tray, slot covers | - | ESTIMATE |
| Side on which the boards sit | obServer shows them in the view from the right | DOCUMENTED; their depth from the side ESTIMATE |
| Order of the steps | the door is ICL's; the rest follows what is in the way of what | ESTIMATE |

The wiring inside is left out: no source shows any of it. Four of the wires that must be there are the disk controller's cable, the diskette cable, the supply's loom and the control board's lead.

## Pictures looked at, never copied

Brochure pages (copyright the maker), ICL's icons and TH99's line drawings are for comparison only; nothing of them is in a texture.
