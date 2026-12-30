# Atari TT030, TTM194, keyboard and mouse: sources

The photographs are for local comparison only and never in this repository. File names are those of the modelling folder `muut/kuvat/tt030`.
P = pictures of atari-computermuseum.de/tt030.htm (`tt_*`): an "a" machine (`tt_opena*`, `tt_boarda`, `tt_backa`, processor on a daughter board, metal shields) and
a "b" machine (`tt_open`, `tt_boardb`, `tt_backb`, `tt_hddb`, processor on the main board, red-brown coated case). **The b machine is modelled.**
S = Atari TT030 Computer Field Service Manual C302483-001, August 1991 (parts list pp. 100-101, disassembly section 4, exploded view). O = Atari TT030 Owner's Manual 1990.
T = Atari TTM194 Owner's Manual C301836-003, 1990. B = Atari TT030 brochure 1990. D = Atari DTP brochure (the desk set, pp. 3, 5, 7, 9).
H = homecomputermuseum.nl, pictures `hcm-*`. M = SM194 Technical Manual 1991 (sister monitor with the same rear box). S, O, T, B, D and M are on archive.org.
"Fit" = cameras of five photographs of P solved together (1.09 px left over); scale from the 47.04 mm screw spacing of the DB-25 sockets and the 2 mm pitch of the cartridge connector.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case size | 491 W x 282.5 D x 92.3 H mm; no published size was found | fit | SCALED |
| Mouldings | base with rear panel; top cover with the wide lid; narrow lid on its own | S parts list, section 4; P tt_open, tt_hddb | seen; wall thickness ESTIMATE |
| Lids, step, skirt | seven grooves 19.05 mm apart, tops of the lids z 92.3, block z 84.3, joint z 18.8 | fit, P tt_top, tt_front, tt_left, tt_right | SCALED; depth of the grooves and pitch of the side ribs ESTIMATE |
| Badge | leaning silver strip, green ATARI, TT030 | P tt_front, S cover | SCALED |
| Lamps `lamp_power`, `lamp_fd0`, `lamp_hd` | leaning slits; the power lamp is green | places P tt_front; green P tt, S parts list | SCALED; colours of the disk lamps ESTIMATE |
| Disk drive front | cross-shaped opening, two finger scoops, dust flap `flap_fd0`, leaning eject button `button_eject` | P tt_front, tt_drives | SCALED; hinge angle, travel and the dark room behind ESTIMATE |
| Rear | SCSI, floppy, ACSI, printer, VGA monitor, two modem ports, VME slot with Atari's plate of two serial ports, audio, inlet, switch, one round fan grille | P tt_backb, conn_tt; O | SCALED |
| Left side | reset, LAN, MIDI out and in, cartridge, keyboard | P tt_left | SCALED |
| Underside | 4 feet, 9 visible screws, label 208 x 56.4 mm (a tenth screw is under it); serial number blank | P tt_bottom | SCALED; small print of the label ESTIMATE |

## Monitor, keyboard, mouse, set

| Item | Modelled | Source | Kind |
|---|---|---|---|
| TTM194 size | 452 W x 368 H (420 with foot) x 381 D mm; 19 inch, picture 360 x 270 mm | T; height with foot B | MEASURED (catalogue) |
| Shape | front frame, control strip, stepped rear box 330 mm wide | D, B, M | SCALED at the front; side profile, split of the depth, relief, wheels and foot plate ESTIMATE |
| Tube | glass radius 800 mm | no picture shows it | ESTIMATE |
| Picture on it | the museum's own capture of Atari System V with Motif, 1280 x 960 | own | own |
| Rear label | drawn after the SM194 | M | ESTIMATE |
| Keyboard | 484 x 171.2 mm, 15.5 mm high in front and 45.6 behind, 10 degrees, keys 19.05 mm, function keys 29.5 mm apart | B (photograph from straight above), P tt_case, H | SCALED; underside, feet, rear jack and depth of the function key channel ESTIMATE |
| Mouse | the STM1 of `atarist` | B, D show the same mouse | as in atarist/sources.md |
| Set | monitor on the computer, keyboard in front, mouse on the right | D | seen; course of the cables and pin side of the video plugs ESTIMATE |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Revision | board CA400770 with the MC68030 at 33 MHz rating soldered on it, sticker CA401146-001 REV.H | P tt_boardb, tt_cpu | seen |
| Board | 456 x 261 mm; 62 DIP chips, 17 square chips, connectors, holes | P tt_boardb squared up on pin rows, sockets and case screws, about 3 mm at worst | SCALED; prints that cannot be read are left blank; some values of small parts, tracks and the solder side ESTIMATE |
| Chip prints | processor, coprocessor, video, bus, DMA and memory chips, ROMs | P tt_cpu, tt_fpu, tt_video, tt_dmac_glue, tt_tos, tt_acia, tt_scc | seen; prints of some small logic chips ESTIMATE |
| ST RAM board | two rows of eight chips, C301220 controller, two 96-way joints | P tt_open, tt_hddb | SCALED |
| TT RAM board | four upright cards and a socketed C300869 | P tt_ttram: this board is from the a machine; the b machine holds another make with memory modules | SCALED |
| Power supply | Phihong PSM-5341, steel box, fan at the rear | P tt_open, tt_opena4-6; S | SCALED; height, side slots and lower text of the label ESTIMATE |
| VME housing | sheet box with the loudspeaker on it, Atari's plate, backplane with 96-way socket and two ribbons | P tt_open, tt_dmac_glue, tt_vme1; S parts list | SCALED; heights and the cut for a case post ESTIMATE |
| Hard disk | 3.5 inch SCSI disk in a bracket under the narrow lid, board down | P tt_hdda, tt_opena | SCALED; back of the disk ESTIMATE |
| Floppy disk drive | on a steel plate with 4 + 4 screws under the wide lid | P tt_open, tt_drives; S | SCALED; body and rear ESTIMATE |
| Coating | red-brown on the inside of all three mouldings | P tt_open | seen; exact borders ESTIMATE |
| Rear shield, insulating sheet | long zinc-plated sheet, fibre sheet under the board | P tt_open; S parts list | seen; outline of cuts ESTIMATE |
| Posts of the case, fins, slots in the lids | as the holes underneath and in the board | P tt_open, tt_bottom | places SCALED, sizes ESTIMATE |
| Order of the steps | screws, narrow lid, top cover, drives, power supply, memory boards, VME housing, main board | S section 4 | the disk drives stay near their lids; ways of the parts and loose leads ESTIMATE |
| Left out | leads of the lamps and of the loudspeaker, clips of the ribbons | | |
