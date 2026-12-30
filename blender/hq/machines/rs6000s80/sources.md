# IBM RS/6000 Enterprise Server S80 (7017-S80, 1999): sources and sizes

Left and right as seen from the front, unless a line says "rear". Millimetres. The set is a system rack with 24 processors and two I/O racks with two drawers each.
Pictures and manuals are references only and are not in the repo. K = `muut/kuvat/rs6000s80/` of the work folder.

SERVICE = S80/S85 Service Guide SA38-0558 (`ohje-huolto`), USER = User's Guide SA38-0557 (`ohje-kaytto`), INSTALL = Installation Guide SA38-0582 (`ohje-asennus`),
RACK = rack manual (`ohje-rakki`), BOOK = pSeries 680 Handbook SG24-6023 (`ohje-s80kasikirja`), SYSTEMS = RS/6000 Systems Handbook 2000 (`ohje-kasikirja`),
S7A = IBM's front photograph of the S7A, the model before it with the same covers, BROCHURE = IBM's brochure picture of the S80, SALES = IBM's sales manual page.

## Sizes and places
| What | Value | Kind | Source |
|---|---|---|---|
| System rack | 567 x 1577 x 1041 (W x H x D), 400 kg | MEASURED | SALES, INSTALL |
| I/O rack | 650 x 1577 x 1019, 32 units | MEASURED | SALES, INSTALL |
| Order of the racks: second I/O, first I/O, system | gaps of 100 (IBM allows 75 to 125) | MEASURED | INSTALL |
| Row | 2067 wide | MEASURED | sum of the above |
| I/O drawer | 443.2 x 440 x 843.2, ten units: two for the middle blower strip, eight for the rest | MEASURED | SYSTEMS |
| Configuration: 24 processors, 16 memory cards, four I/O drawers | the largest IBM sold | MEASURED | SYSTEMS, BOOK |
| Outlines of the covers, slots, name plates, long door panel, perforated fields | | SCALED | S7A, checked against BROCHURE |
| Pitch of the perforation, depth of the slots, tilt of the long panel | | ESTIMATE | too small in both pictures |
| Paint, near black | | seen | BROCHURE |
| Rear covers of the system rack | like the front, without marks | ESTIMATE | SERVICE says only that they lift off the same way |
| Rear door of the I/O rack, louvres, latch | | SCALED; latch and lower edge ESTIMATE | RACK |
| Stabilizer plate on the floor, 86 before the rack | | shape SCALED, depth ESTIMATE | RACK, BROCHURE |
| Casters | places SCALED, size ESTIMATE | | RACK |
| Drawer front and rear: covers, bays, sockets, fourteen slots | | SCALED | SERVICE, front and rear views of the drawer |
| Colours of the drawers | black front, plain metal rear | ESTIMATE | no photograph |
| Operator panel: display, three buttons, power switch, two lamps | | SCALED | USER, SERVICE |
| Empty places in the racks | filler plates | seen | RACK |
| Ways of all cables | | ESTIMATE | what joins what: INSTALL |

## Console
| What | Kind | Source |
|---|---|---|
| Display `mon_p260`, IBM P260, black, available from October 1999 | seen | SYSTEMS: the S80 takes the GXT130P graphics card, and table 120 lists the P260 for that card. Sizes: `mon_p260/sources.md` |
| Black 101-key keyboard, black three-button mouse | seen | SERVICE lists both as parts of the S80. That those in the photos below are the same parts: ESTIMATE |
| Keyboard: case and key plan | SCALED | SYSTEMS, figures 11, 13 and 14, IBM's photos of the 7043-150, 7043-260 and 7044-270 sets. They show the case and the last row of the KB-7953, already measured for `pc300pl/sources.md`, without its three Windows keys |
| Palm rest in two parts, stepped at the number pad | outline SCALED, section and heights ESTIMATE | figures 11 and 13 |
| Legends | words after the KB-7953, pale on black seen | figures 11 and 13; too small to read there |
| Lamps num, caps, scroll | places SCALED, green ESTIMATE | as the KB-7953; figure 11 shows them over the number pad |
| Mouse: black, grey sides, narrow front | seen in figures 11, 13 and 14; the form is that of `set_p5550q_mouse`, size ESTIMATE | figure 11 |
| Mouse: three buttons | number from SERVICE, joints ESTIMATE | no photo shows its front |
| Ways of the leads over the floor to the first I/O rack | ESTIMATE | |
| Table `table_es40`, 900 x 700 x 720 | our own choice | the display's rear stands out 62 over its edge, its foot is wholly on it |

The mains cord of the display is left out. The AIX 4.3.3 beside it is emulated on an RS/6000 40P, and the page says so. The still picture on the screen is that station's own desktop.

## Lamps and parts that open
| What | Lit means | Source |
|---|---|---|
| power (green), attention | the machine runs; a fault, dark when all is well | USER; colour of attention ESTIMATE |
| drawer_power (green), supply_power (green) | the drawer and its supplies run | SERVICE |
| cd, fd0 | the drive reads | places SCALED; colour of cd ESTIMATE |
| door_panel | the small door over the operator panel | USER; hinge side SCALED from S7A |
| door_front_io1/io2, door_rear_io1/io2 | doors of the I/O racks | RACK; angle ESTIMATE |
| num, caps, scroll (`rs6000s80_set`) | the locks of the keyboard | places SCALED, green ESTIMATE |
| tray_cd | the drive's drawer, behind door_front_io1 | SERVICE |
The lamps of the disks are not shown in any drawing found, so they are not modelled.

## Inside
No photograph of an open S80 was found. Everything follows the drawings of SERVICE and the card tables of BOOK; places in `inlay.py`.

| What | Kind | Source |
|---|---|---|
| Order of the work and what comes off with what | seen | SERVICE, removal procedures |
| Slots of the front and rear cages, ten regulators, six places of bulk supplies with one filler | MEASURED (order), SCALED (widths) | SERVICE, BOOK |
| Four blowers, AC box, power control card | SCALED | SERVICE |
| Depths in the system rack | SCALED from drawings in perspective: the weakest sizes here | SERVICE |
| Memory, processor, clock and I/O hub cards as shut covers with two latches | seen | SERVICE. BOOK gives only a block diagram of the processor card, so its board is not shown |
| Hinge of the operator panel at the right | ESTIMATE | SERVICE says only that it swings out after two screws |
| Three shields; openings of the rear ones | plates SCALED, openings ESTIMATE | SERVICE |
| Drawer: blower, covers, disk carriers, drives, indicator card, supplies with their two fans, tray with the I/O board | SCALED | SERVICE, exploded view with 36 numbered parts |
| Drive in the disk carrier, tape drive's kind | ESTIMATE | any 3.5 inch disk; the customer chose the drive |
| I/O board: slots and rear sockets SCALED; chips and tracks ESTIMATE | | SERVICE |
| Adapters: two SCSI, graphics, Ethernet, service processor | that these belong in the primary drawer: seen; slots of the others than the service processor, and the boards' look: ESTIMATE | BOOK, INSTALL |
| Colours of everything inside | ESTIMATE | |
