# HP 9000 Model 370: what each detail is modelled from

Code: `model.py`, `layout.py`, `art.py`, `case.py`, `rear.py`, `disk.py`, `monitor.py`, `desk.py`, `cables.py`, `live.py`; opened: `open.py`, `boards.py`, `units.py`, `inlayout.py`, `inart.py`. Photos and manual pages are private references: nothing from them is in this repo.

**Version:** Model 370 (68030, 33 MHz, processor board 98579-66515) in the four-slot cabinet it shares with the 330 and 350, with the 98550A colour video board, on an HP 7958A disc drive. The Model 370 has no disc of its own.
**References**, folder `muut/kuvat/hp370/` (list with addresses, authors and licences in its LAHTEET.md): `c-370-*` photos of a 370 inside and out, `c-300-*` the family, `b-*` single boards, keyboard, mouse and module; SM = HP's service manual for the 330, 350 and 370; IR = HP's installation reference for peripherals; OM = owner's manual of the 7958A.
MEASURED = printed in a manual or a connector standard; SCALED = measured in a photo; ESTIMATE = no source shows it well enough.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Computer, outside | 325 x 376 x 130 mm | SM table 1-3 | MEASURED |
| Front | 19 louvres 5.26 mm apart, name plate, LINE key, lamp | front photos | SCALED |
| Rear | four slots at the left, supply at the right, every hole and slot | square rear photo, 4.83 pixels a millimetre | SCALED |
| Slots from the top | system interface, processor, memory, video | SM chapter 2, rear photos | as documented |
| Plate over slots 2 and 3 | two-board system bus cover | the four-board plate in a photo | ESTIMATE of its pattern of holes |
| Interface board's ports | LAN (BNC), RS-232, sound, HP-HIL, HP-IB, fixed high-speed HP-IB cable | rear photos | SCALED |
| LAN cap | 50 ohm cap in place of a network cable | rear photo | SCALED |
| Disc drive HP 7958A | 325 x 285 x 132 mm, fan, mains inlet, HP-IB socket | OM; photos | MEASURED size, SCALED rear |
| Monitor HP 98752A | case 480 x 392 mm | photos of the 98752A, scale from the tube of the same maker | SCALED, overall size not confirmed by a manual |
| Picture | 352 x 281.6 mm, 5:4, 1280 x 1024 | 98550A documents; the museum's own capture | shape MEASURED, size SCALED |
| Glass | curve of 850 mm radius | none | ESTIMATE |
| Monitor's foot | plain block under the control pod | none shows it well | ESTIMATE |
| Keyboard HP 46021A | 448 x 216 mm, US layout | photos from above | SCALED; heights ESTIMATE |
| Mouse HP 46060A | 65 x 103 mm, two buttons | photos from above and below | SCALED; heights ESTIMATE |
| HP-HIL/audio extension HP 46081A | 87 x 62 x 24 mm | photos | SCALED; height ESTIMATE |
| Cords | which plug goes where | IR | routes on the desk ESTIMATE |
| Colours | case #cfc9ba, bezel of the monitor #918d85 | photos in daylight | SCALED |

## Lamps and parts that open

| Name | What | Source | Status |
|---|---|---|---|
| `lamp_power`, `lamp_hd` | green lamps "LINE ON" of computer and drive | front photos, OM | colour of the light ESTIMATE |
| `lamp_monitor` | green lamp beside the monitor's switch | photo of the pod | colour of the light ESTIMATE |
| `button_line`, `button_disc` | LINE keys, 5 mm in | front photos, SM | travel ESTIMATE |
| `button_monitor`, `button_mouse_left`, `button_mouse_right` | switch and mouse buttons | photos | travel ESTIMATE |

## Inside

Order of the steps: SM chapter 2. The supply comes out first because the rod of its switch runs through the fan housing to the front; the boards leave at the rear; the motherboard sits on the fan housing, which comes out at the front once the boards are out.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Processor board 98579-66515 | 110 small chips in their places, 68030 and 68882, two 40-way headers, three oscillators | `b-98579-66515_F` squared up, 6.1 pixels a millimetre (from the 2.54 mm pin pitch) | places SCALED, heights ESTIMATE |
| Interface board | 82 small chips, twelve large, 1TD4-0401 on its green carrier, battery, plug of the fixed HP-IB cable; no SCSI board on it | `c-370-io-interface-board_*` squared up, 5.94 | places SCALED, heights ESTIMATE |
| Memory board 98258-66520 | 140 small chips, connector for the upper board | `c-370-memory-baseboard-98258-66520_*` squared up, 6.1 | places SCALED, heights ESTIMATE |
| Upper memory board 98258B | 196 x 262 mm, six rows of twelve memory chips | photo in perspective, both sides | size and rows ESTIMATE from that photo |
| 98550A video board | revision 98550-66573, six 1SH6-0086, one 1SH8-0088, 88 memory chips on edge, converter under a black cooler | photo from above squared up, 5.55 | places SCALED, heights ESTIMATE |
| Small capacitors | between neighbouring chips of a row | the same photos | colour SCALED, number approximate |
| Print on chips | type numbers read from the photos; chips that cannot be read are left plain | the same photos | dates and maker's marks left out |
| Heights of the four boards | 30 mm apart | rear photos | SCALED |
| Bus board in the rear cover | two sockets AMP 534854-1 | photo of the four-board one | shortened to two: ESTIMATE |
| Motherboard | two sockets a slot, upright socket for the supply, air holes | photos of empty cases | outline, holes and tracks ESTIMATE |
| Power lamp | lamp on a bracket before the large fan, its own lead and plug | front photos | place SCALED, bracket ESTIMATE |
| Fans | 119 mm in front of the boards, 80 mm in front of the supply | front photos without the panel | places SCALED, depths ESTIMATE |
| Fan housing | sheet with a cross in each opening, plugs and leads | front photos | flanges ESTIMATE |
| Power supply 0950-1760 | board, bent heat sinks, cover in two heights, label, pull ring, blue switch and rod | two photos of it out of the case | proportions SCALED, parts and depth ESTIMATE |
| Card cage | walls and plastic guides | photos of empty cases | guides ESTIMATE |
| Tracks, undersides | drawn, courses invented | - | ESTIMATE |

Leads that were plugged into the computer are left out of the opened view, with the disc drive's cable, which cannot really be taken off the interface board.
